#!/usr/bin/env python3
"""Regression tests for `run_core_conformance.py`: the runner must FAIL when it should.

A corpus runner that prints "ok" proves nothing unless a broken corpus makes it
print something else. Each case here copies the real corpus to a temporary
directory, breaks one thing, and checks that the runner reports that thing.

Standalone, like the other suites in `scripts/` (no pytest):

    python scripts/test_core_conformance.py

Exits 0 when every case passes, 1 otherwise.
"""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_core_conformance as R  # noqa: E402

ROOT = R.ROOT
CORPUS = R.DEFAULT_CORPUS
GENRES = ROOT / "genres"
PACKS = ("action", "casual", "combat", "puzzle", "racing", "rpg", "shooter", "sports",
         "strategy", "survival-crafting")

PASS = FAIL = 0


def check(label, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS {label}")
    else:
        FAIL += 1
        print(f"  FAIL {label} {detail}")


def read(corpus, scenario_id):
    return json.loads((corpus / f"{scenario_id}.json").read_text(encoding="utf-8"))


def write(corpus, scenario):
    (corpus / f"{scenario['id']}.json").write_text(json.dumps(scenario, indent=2),
                                                   encoding="utf-8")


def broken(mutate):
    """Run the runner on a copy of the corpus after `mutate(copy_dir)`.

    Returns the list of reported problems: the failures of a completed run, or
    the lines of the CorpusError that stopped it from loading.
    """
    with tempfile.TemporaryDirectory(prefix="ugas-core-") as tmp:
        corpus = Path(tmp) / "conformance" / "core"
        shutil.copytree(CORPUS, corpus)
        mutate(corpus)
        try:
            return R.run(corpus, GENRES)["failures"]
        except R.CorpusError as exc:
            return str(exc).splitlines()


def expect_failure(label, mutate, *needles):
    problems = broken(mutate)
    text = "\n".join(problems)
    check(label, bool(problems) and all(n in text for n in needles),
          f"got {problems[:3]!r}")


def edit(scenario_id, change):
    """A mutation that rewrites one scenario through `change(scenario)`."""
    def mutate(corpus):
        scenario = read(corpus, scenario_id)
        change(scenario)
        write(corpus, scenario)
    return mutate


print("== 1. The checked-in corpus ==")
baseline = R.run()
check("the corpus passes against the reference implementation",
      not baseline["failures"], f"got {baseline['failures'][:3]!r}")
check("an untouched copy passes too (the harness below starts from green)",
      broken(lambda corpus: None) == [])
scenarios = R.load_corpus(CORPUS)
by_series = {}
for scenario in scenarios:
    by_series.setdefault(scenario["series"], []).append(scenario)
check("every series has scenarios", sorted(by_series) == sorted(R.SERIES),
      f"got {sorted(by_series)}")
covered = {s["pack"]["name"] for s in by_series.get("G", [])}
check("every genre pack has a G scenario built from its real entity files",
      covered == set(PACKS), f"missing {sorted(set(PACKS) - covered)}")
check("G scenarios load a pack; the other series are self-contained",
      all("pack" in s for s in by_series.get("G", []))
      and all("world" in s for s in scenarios if s["series"] != "G"))
check("every expectation is checked (the count is not zero or truncated)",
      baseline["checks"] == sum(len(s["expect"]) for s in scenarios)
      and baseline["checks"] > len(scenarios))

print("== 2. A wrong expectation fails ==")
def wrong_value(scenario):
    scenario["expect"][0]["current"]["Damage"] = 487.0
expect_failure("a wrong Current Value", edit("C01-spec-worked-example", wrong_value),
               "C01-spec-worked-example", "current.Damage", "expected 487.0", "got 487.5")
def wrong_base(scenario):
    scenario["expect"][-1]["base"]["Health"] = 120
expect_failure("a wrong Base Value (the pre-re-clamp answer)",
               edit("B06-over-cap-hit-is-visible", wrong_base), "base.Health",
               "expected 120", "got 70.0")
def wrong_count(scenario):
    next(e for e in scenario["expect"] if e["check"] == "executions")["count"] = 59
expect_failure("a wrong execution count", edit("P04-sixty-executions-in-one-second", wrong_count),
               "count: expected 59, got 30")
def wrong_tag(scenario):
    scenario["expect"][1]["tags"]["State.Debuff.Burning"] = 1
expect_failure("a wrong tag count", edit("T01-two-effects-one-tag", wrong_tag),
               "tags.State.Debuff.Burning: expected 1, got 2")
def wrong_parent(scenario):
    scenario["expect"][1]["all_tags"]["State"] = 1
expect_failure("a wrong parent (AllTagCounts) count", edit("T03-parent-counts", wrong_parent),
               "all_tags.State: expected 1, got 2")
def wrong_outcome(scenario):
    next(e for e in scenario["expect"] if e.get("id") == "c")["outcome"] = "applied"
expect_failure("a wrong application outcome",
               edit("X08-max-instances-rejects-in-parallel", wrong_outcome),
               "outcome: expected 'applied', got 'rejected'")
def wrong_sequence(scenario):
    events = next(e for e in scenario["expect"] if e["check"] == "events")
    events["sequence"][-1]["at"] = 6.5
expect_failure("a wrong event time", edit("X07-merge-keeps-the-period-schedule", wrong_sequence),
               "sequence: expected")
def wrong_order(scenario):
    events = next(e for e in scenario["expect"] if e["check"] == "events")
    seq = events["sequence"]
    seq[-2], seq[-1] = seq[-1], seq[-2]
expect_failure("events in the wrong order (expiry before the execution at expiry)",
               edit("P03-execution-at-expiry-precedes-removal", wrong_order),
               "sequence: expected")
def wrong_affordable(scenario):
    next(e for e in scenario["expect"]
         if e["check"] == "affordable" and e["at"] == 8)["affordable"] = True
expect_failure("a wrong cost check", edit("G01-strategy-unit-energy", wrong_affordable),
               "affordable: expected True, got False")
def wrong_pack_value(scenario):
    scenario["expect"][0]["current"]["WeaponDamage"] = 15.0
expect_failure("a wrong value in a genre-pack scenario",
               edit("G10-rpg-weapon-damage", wrong_pack_value),
               "current.WeaponDamage: expected 15.0, got 18.0")

print("== 3. Float tolerance ==")
def nudge(delta):
    def change(scenario):
        mud = next(e for e in scenario["expect"] if e.get("at") == 3)
        mud["current"]["TireGripMultiplier"] = 0.44 + delta
    return edit("G05-racing-surface-grip", change)
check("0.44 matches 1.0 x 0.4 x 1.1 (binary residue is tolerated)",
      abs(1.0 * (1 - 0.6) * 1.1 - 0.44) > 0 and broken(nudge(0.0)) == [])
check("a difference of 1e-12 is tolerated", broken(nudge(1e-12)) == [])
expect_failure("a difference of 1e-6 is not", nudge(1e-6), "current.TireGripMultiplier")
check("numbers_equal rejects a boolean and a string",
      not R.numbers_equal(True, 1) and not R.numbers_equal("1", 1) and R.numbers_equal(1, 1.0))
check("numbers_equal takes a looser tolerance, and still rejects a boolean under it",
      not R.numbers_equal(0.44000002, 0.44) and R.numbers_equal(0.44000002, 0.44, 1e-5, 1e-5)
      and not R.numbers_equal(True, 1, 1e-5, 1e-5))

print("== 4. Strict JSON ==")
def duplicate_key(corpus):
    path = corpus / "C01-spec-worked-example.json"
    text = path.read_text(encoding="utf-8")
    # A second "duration" after the first: json.loads would silently keep the last.
    path.write_text(text.replace('"duration": 1,', '"duration": 99,\n  "duration": 1,', 1),
                    encoding="utf-8")
expect_failure("a duplicate key", duplicate_key, "C01-spec-worked-example.json",
               "duplicate key 'duration'")
def nested_duplicate(corpus):
    path = corpus / "C01-spec-worked-example.json"
    text = path.read_text(encoding="utf-8")
    assert '"Damage": 487.5' in text
    path.write_text(text.replace('"Damage": 487.5', '"Damage": 1,\n "Damage": 487.5', 1),
                    encoding="utf-8")
expect_failure("a duplicate key inside an expectation", nested_duplicate,
               "duplicate key 'Damage'")
def nan_constant(corpus):
    path = corpus / "C01-spec-worked-example.json"
    path.write_text(path.read_text(encoding="utf-8").replace('"Damage": 487.5', '"Damage": NaN', 1),
                    encoding="utf-8")
expect_failure("a NaN constant", nan_constant, "non-finite number NaN")
def overflow(corpus):
    path = corpus / "C01-spec-worked-example.json"
    path.write_text(path.read_text(encoding="utf-8").replace('"Damage": 487.5', '"Damage": 1e999', 1),
                    encoding="utf-8")
expect_failure("a number that overflows to infinity", overflow, "non-finite number")
def truncated(corpus):
    path = corpus / "C01-spec-worked-example.json"
    path.write_text(path.read_text(encoding="utf-8")[:-20], encoding="utf-8")
expect_failure("truncated JSON", truncated, "not valid JSON")

print("== 5. The file set must equal the manifest ==")
def drop_manifest_entry(corpus):
    manifest = json.loads((corpus / "manifest.json").read_text(encoding="utf-8"))
    manifest["scenarios"].remove("T01-two-effects-one-tag")
    (corpus / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
expect_failure("a scenario file missing from the manifest", drop_manifest_entry,
               "T01-two-effects-one-tag.json: unexpected file")
expect_failure("a deleted scenario",
               lambda corpus: (corpus / "T01-two-effects-one-tag.json").unlink(),
               "T01-two-effects-one-tag.json", "missing")
def wrong_extension(corpus):
    (corpus / "T01-two-effects-one-tag.json").rename(corpus / "T01-two-effects-one-tag.JSON")
expect_failure("a mis-extensioned scenario (.JSON) is both missing and unexpected",
               wrong_extension, "T01-two-effects-one-tag.json: listed in manifest.json",
               "T01-two-effects-one-tag.JSON: unexpected file")
def stray_yaml(corpus):
    (corpus / "T09-extra.yaml").write_text("id: T09-extra\n", encoding="utf-8")
expect_failure("a stray non-JSON file", stray_yaml, "T09-extra.yaml: unexpected file")
expect_failure("a nested directory", lambda corpus: (corpus / "more").mkdir(),
               "more: unexpected directory")
expect_failure("a deleted manifest", lambda corpus: (corpus / "manifest.json").unlink(),
               "manifest.json", "cannot read")
def empty_manifest(corpus):
    (corpus / "manifest.json").write_text('{"scenarios": []}', encoding="utf-8")
expect_failure("an empty manifest does not pass as zero scenarios", empty_manifest,
               "no scenarios listed")
def duplicated_entry(corpus):
    manifest = json.loads((corpus / "manifest.json").read_text(encoding="utf-8"))
    manifest["scenarios"].append(manifest["scenarios"][0])
    (corpus / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
expect_failure("a duplicated manifest entry", duplicated_entry, "sorted and unique")
def extra_manifest_key(corpus):
    manifest = json.loads((corpus / "manifest.json").read_text(encoding="utf-8"))
    manifest["skip"] = ["C01-spec-worked-example"]
    (corpus / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
expect_failure("an unknown manifest key", extra_manifest_key, "manifest.json: expected")
def renamed(corpus):
    scenario = read(corpus, "C01-spec-worked-example")
    scenario["id"] = "C02-same-channel-adds"
    (corpus / "C01-spec-worked-example.json").write_text(json.dumps(scenario),
                                                         encoding="utf-8")
expect_failure("an id that does not match its file name", renamed,
               "does not match the file name")
def wrong_series(scenario):
    scenario["series"] = "B"
expect_failure("a series that does not match the id",
               edit("C01-spec-worked-example", wrong_series), "does not match the id prefix")

print("== 6. The format is closed: unknown fields fail ==")
def unknown(path_fn, key="note"):
    def change(scenario):
        path_fn(scenario)[key] = "x"
    return edit("C08-override-priority", change)
expect_failure("an unknown top-level field", unknown(lambda s: s),
               "C08-override-priority.json", "'note' was unexpected")
expect_failure("an unknown world field", unknown(lambda s: s["world"]), "world")
expect_failure("an unknown attribute field", unknown(lambda s: s["world"]["attributes"][0]),
               "world/attributes/0")
expect_failure("an unknown effect field (a typo of Priority is not a default)",
               unknown(lambda s: s["world"]["effects"][0], "Priorty"), "world/effects/0")
expect_failure("an unknown modifier field",
               unknown(lambda s: s["world"]["effects"][0]["Modifiers"][0]),
               "world/effects/0/Modifiers/0")
expect_failure("an unknown timeline field", unknown(lambda s: s["timeline"][0]), "timeline/0")
expect_failure("an unknown expectation field", unknown(lambda s: s["expect"][0]), "expect/0")
expect_failure("an unknown clamping key",
               edit("B01-static-bounds-on-write",
                    lambda s: s["world"]["attributes"][0]["Clamping"].update({"min": 0})),
               "world/attributes/0/Clamping")
expect_failure("an unknown pack field",
               edit("G16-combat-block-slows-movement", lambda s: s["pack"].update({"x": 1})),
               "pack")
expect_failure("an unknown check kind",
               edit("C08-override-priority", lambda s: s["expect"][0].update({"check": "value"})),
               "expect/0")
expect_failure("an expectation with no moment",
               edit("C08-override-priority", lambda s: s["expect"][0].pop("at")), "expect/0")
expect_failure("an expectation that asserts nothing",
               edit("C08-override-priority", lambda s: s["expect"][0].pop("current")),
               "expect/0")
expect_failure("a scenario with no expectations",
               edit("C08-override-priority", lambda s: s.update({"expect": []})), "expect")
expect_failure("a scenario citing no spec section",
               edit("C08-override-priority", lambda s: s.update({"spec": []})), "spec")
expect_failure("both a world and a pack",
               edit("C08-override-priority",
                    lambda s: s.update({"pack": {"name": "rpg", "controller": "GC_PlayerCharacter"}})),
               "C08-override-priority.json")
expect_failure("an Instant effect that grants tags (9.7)",
               edit("C10-instant-add-writes-base",
                    lambda s: s["world"]["effects"][0].update({"GrantedTags": ["State.Hit"]})),
               "world/effects/0")
expect_failure("a HasDuration effect without a Duration",
               edit("C10-instant-add-writes-base",
                    lambda s: s["world"]["effects"][1].pop("Duration")),
               "world/effects/1")

print("== 7. References inside a scenario ==")
expect_failure("a timeline entry naming an unknown effect",
               edit("C08-override-priority", lambda s: s["timeline"][0].update({"apply": "Frieze"})),
               "unknown effect 'Frieze'")
expect_failure("an expectation naming an unknown attribute",
               edit("C08-override-priority",
                    lambda s: s["expect"][0].update({"current": {"MoveSped": 0}})),
               "unknown attribute 'MoveSped'")
expect_failure("an expectation naming an unknown timeline id",
               edit("X08-max-instances-rejects-in-parallel",
                    lambda s: s["expect"][0].update({"id": "z"})),
               "unknown timeline id 'z'")
expect_failure("a timeline out of time order",
               edit("C08-override-priority", lambda s: s["timeline"].reverse()),
               "not in time order")
expect_failure("a duplicate timeline id",
               edit("X08-max-instances-rejects-in-parallel",
                    lambda s: s["timeline"][1].update({"id": "a"})),
               "duplicate timeline id 'a'")
expect_failure("an expectation past the scenario's duration",
               edit("C08-override-priority", lambda s: s["expect"][0].update({"at": 50})),
               "past the scenario's duration")
# §9.1: a Modifier on an attribute the controller does not register is skipped, so a
# typo'd attribute is not a corpus error; the expectations it no longer meets catch it.
expect_failure("a modifier on an attribute the world does not declare is skipped",
               edit("C08-override-priority",
                    lambda s: s["world"]["effects"][0]["Modifiers"][0].update({"Attribute": "Speed"})),
               "current.MoveSpeed: expected 0, got 300")
expect_failure("two effects with one name",
               edit("C08-override-priority",
                    lambda s: s["world"]["effects"][1].update({"Name": "Freeze"})),
               "duplicate effect name 'Freeze'")

print("== 8. The genre-pack adapter refuses what it cannot model ==")
expect_failure("an unknown pack",
               edit("G16-combat-block-slows-movement", lambda s: s["pack"].update({"name": "combatt"})),
               "genre pack 'combatt'")
expect_failure("an unknown controller",
               edit("G16-combat-block-slows-movement",
                    lambda s: s["pack"].update({"controller": "GC_Nobody"})),
               "no controller named 'GC_Nobody'")
expect_failure("an effect that scores through an Execution Calculation (engine seam)",
               edit("G08-puzzle-combo-and-cascade",
                    lambda s: s["timeline"].insert(0, {"at": 0, "apply": "GE_MatchClear"})),
               "GE_MatchClear", "['Executions']", "cannot model")
expect_failure("a live AttributeBased magnitude whose backing attribute changes",
               edit("G09-casual-income-rate",
                    lambda s: s["pack"].update({"attributes": ["CurrencyPerSecond", "Currency"]})),
               "GE_PassiveIncome", "backing attribute 'CurrencyPerSecond' is modified")
expect_failure("a scope that cuts an attribute from its bound",
               edit("G13-shooter-shield-regeneration",
                    lambda s: s["pack"].update({"attributes": ["Shield"]})),
               "Shield is bounded by 'MaxShield'")
expect_failure("a base_values entry for an unknown attribute",
               edit("G13-shooter-shield-regeneration",
                    lambda s: s["pack"].update({"base_values": {"Sheild": 20}})),
               "unknown attribute 'Sheild'")
check("the scope really drops other modifiers: the survival world has three attributes",
      [a["Name"] for a in R.pack_world(read(CORPUS, "G03-survival-sprint-drains-stamina"),
                                       GENRES)["attributes"]]
      == ["MaxStamina", "Stamina", "MoveSpeed"],
      str([a["Name"] for a in R.pack_world(read(CORPUS, "G03-survival-sprint-drains-stamina"),
                                           GENRES)["attributes"]]))
rpg = R.pack_world(read(CORPUS, "G10-rpg-weapon-damage"), GENRES)
strength = next(e for e in rpg["effects"] if e["Name"] == "GE_MainStat_Strength")
check("a constant AttributeBased magnitude is evaluated from the pack's numbers",
      strength["Modifiers"] == [{"Attribute": "WeaponDamage", "Operation": "Multiply",
                                 "Magnitude": 0.5, "Channel": "MainStat"}],
      str(strength["Modifiers"]))
check("startup effects come from the controller file, in declared order",
      rpg["startup"] == ["GE_MainStat_Strength", "GE_Weapon_FireSword"]
      and rpg["owned_tags"] == ["State.Alive", "Class.Barbarian"], str(rpg["startup"]))
def edit_pack_file(corpus):
    """A pack edit must change the outcome: the scenario reads the real files."""
    genres = corpus.parent.parent / "genres"
    shutil.copytree(GENRES / "combat", genres / "combat")
    path = genres / "combat" / "entities" / "effect_blocking.yaml"
    text = path.read_text(encoding="utf-8")
    assert "Value: -0.5" in text
    path.write_text(text.replace("Value: -0.5", "Value: -0.25"), encoding="utf-8")
with tempfile.TemporaryDirectory(prefix="ugas-core-") as tmp:
    corpus = Path(tmp) / "conformance" / "core"
    shutil.copytree(CORPUS, corpus)
    for name in list(json.loads((corpus / "manifest.json").read_text())["scenarios"]):
        if name != "G16-combat-block-slows-movement":
            (corpus / f"{name}.json").unlink()
    (corpus / "manifest.json").write_text(
        json.dumps({"scenarios": ["G16-combat-block-slows-movement"]}), encoding="utf-8")
    edit_pack_file(corpus)
    failures = R.run(corpus)["failures"]  # default genres: beside conformance/
check("editing a pack's entity file changes a G scenario's result (it is really loaded)",
      any("current.MoveSpeed: expected 250, got 375.0" in f for f in failures),
      f"got {failures[:2]!r}")

print("== 9. Checking another runtime's observations (--results) ==")
def reference_observations():
    observed = {}
    for scenario in scenarios:
        reference = R.Reference(scenario, GENRES)
        observed[scenario["id"]] = [reference.observe(e) for e in scenario["expect"]]
    return json.loads(json.dumps(observed))  # what an adapter's JSON file would hold

good = reference_observations()
check("the reference's own observations pass",
      R.run(CORPUS, GENRES, good)["failures"] == [])
def with_results(change):
    results = copy.deepcopy(good)
    change(results)
    return R.run(CORPUS, GENRES, results)["failures"]
def perturb(results):
    results["B06-over-cap-hit-is-visible"][-1]["current"]["Health"] = 100.0
failures = with_results(perturb)
check("an observation that disagrees fails, and only that one",
      len(failures) == 1 and "B06-over-cap-hit-is-visible" in failures[0]
      and "expected 70, got 100.0" in failures[0], f"got {failures!r}")
failures = with_results(lambda r: r.pop("T01-two-effects-one-tag"))
check("a scenario missing from the results fails",
      len(failures) == 1 and "T01-two-effects-one-tag" in failures[0], f"got {failures!r}")
failures = with_results(lambda r: r["T01-two-effects-one-tag"].pop())
check("too few observations fail", len(failures) == 1 and "one observation per" in failures[0])
failures = with_results(lambda r: r.update({"Z99-made-up": []}))
check("an unknown scenario id in the results fails",
      len(failures) == 1 and "Z99-made-up" in failures[0], f"got {failures!r}")
def boolean_count(results):
    results["T01-two-effects-one-tag"][0]["tags"]["State.Debuff.Burning"] = True
check("a boolean is not a tag count of 1", len(with_results(boolean_count)) == 1)
def float_count(results):
    results["P04-sixty-executions-in-one-second"][1]["count"] = 60.0
check("an execution count must be an integer", len(with_results(float_count)) == 1)
def missing_key(results):
    del results["C01-spec-worked-example"][0]["base"]
failures = with_results(missing_key)
check("an observation missing an asserted key fails",
      len(failures) == 1 and "base: missing" in failures[0], f"got {failures!r}")
def string_affordable(results):
    results["G01-strategy-unit-energy"][1]["affordable"] = "false"
check("an affordability must be a boolean", len(with_results(string_affordable)) == 1)
check("a non-object observation fails",
      len(with_results(lambda r: r["C01-spec-worked-example"].__setitem__(0, 487.5))) == 1)
def single_precision(results):
    # What a float32 runtime reports for 0.44 and for an event due at t = 7.
    results["G05-racing-surface-grip"][3]["current"]["TireGripMultiplier"] = 0.4399999976158142
    results["X07-merge-keeps-the-period-schedule"][3]["sequence"][-1]["at"] = 7.000000476837158
failures = with_results(single_precision)
check("single-precision residue fails at the corpus's own tolerance",
      len(failures) == 2 and "current.TireGripMultiplier" in failures[0]
      and "sequence" in failures[1], f"got {failures!r}")
def with_tolerance(change, rel_tol, abs_tol):
    results = copy.deepcopy(good)
    change(results)
    return R.run(CORPUS, GENRES, results, rel_tol, abs_tol)["failures"]
check("and passes at a looser one, for values and for event times",
      with_tolerance(single_precision, 1e-5, 1e-5) == [])
failures = with_tolerance(perturb, 1e-5, 1e-5)
check("a looser tolerance still fails a wrong value",
      len(failures) == 1 and "B06-over-cap-hit-is-visible" in failures[0], f"got {failures!r}")
check("a looser tolerance does not loosen counts, outcomes or booleans",
      len(with_tolerance(float_count, 1e-5, 1e-5)) == 1
      and len(with_tolerance(boolean_count, 1e-5, 1e-5)) == 1
      and len(with_tolerance(string_affordable, 1e-5, 1e-5)) == 1)
try:
    R.run(CORPUS, GENRES, None, 1e-5, 1e-5)
    refused = False
except ValueError:
    refused = True
check("the reference implementation cannot be run at a looser tolerance", refused)

print("== 10. Command line ==")
def cli(*args):
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "run_core_conformance.py"),
                           *args], capture_output=True, text=True, timeout=120)
    return proc.returncode, proc.stdout.strip().splitlines(), proc.stderr
code, out, err = cli()
check("exit 0 and a one-line summary naming the counts",
      code == 0 and len(out) == 1 and err == ""
      and out[0].startswith("core conformance (reference): ok")
      and f"{len(scenarios)} scenarios" in out[0] and "0 failure(s)" in out[0], f"got {out!r}")
with tempfile.TemporaryDirectory(prefix="ugas-core-") as tmp:
    corpus = Path(tmp) / "conformance" / "core"
    shutil.copytree(CORPUS, corpus)
    edit("C01-spec-worked-example", wrong_value)(corpus)
    code, out, err = cli("--corpus", str(corpus), "--genres", str(GENRES))
    check("a failing corpus exits 1, lists the failure and ends with the summary",
          code == 1 and out[0].startswith("FAIL C01-spec-worked-example")
          and "FAILED" in out[-1] and "1 failure(s)" in out[-1] and "Traceback" not in err,
          f"exit {code}, got {out!r} {err!r}")
    duplicate_key(corpus)
    code, out, err = cli("--corpus", str(corpus), "--genres", str(GENRES))
    check("an unloadable corpus exits 1 without a traceback",
          code == 1 and any("duplicate key" in line for line in out)
          and "could not be loaded" in out[-1] and "Traceback" not in err,
          f"exit {code}, got {out!r} {err!r}")
    results_path = Path(tmp) / "observed.json"
    results_path.write_text(json.dumps(good), encoding="utf-8")
    code, out, err = cli("--results", str(results_path))
    check("--results with matching observations exits 0",
          code == 0 and out[-1].startswith("core conformance (results): ok"), f"got {out!r}")
    bad = copy.deepcopy(good)
    perturb(bad)
    results_path.write_text(json.dumps(bad), encoding="utf-8")
    code, out, err = cli("--results", str(results_path))
    check("--results with a wrong observation exits 1",
          code == 1 and "1 failure(s)" in out[-1], f"got {out!r}")
    floats = copy.deepcopy(good)
    single_precision(floats)
    results_path.write_text(json.dumps(floats), encoding="utf-8")
    code, out, err = cli("--results", str(results_path))
    check("--results with single-precision residue exits 1 by default",
          code == 1 and "2 failure(s)" in out[-1], f"got {out!r}")
    code, out, err = cli("--results", str(results_path), "--rel-tol", "1e-5",
                         "--abs-tol", "1e-5")
    check("--rel-tol and --abs-tol pass it, and the summary states the tolerance",
          code == 0
          and out[-1].startswith("core conformance (results, rel-tol 1e-05, abs-tol 1e-05): ok"),
          f"got {out!r}")
    code, out, err = cli("--results", str(results_path), "--rel-tol", "1e-12")
    check("a tolerance tighter than the corpus's own is a usage error",
          code == 2 and out == [] and "at least 1e-09" in err, f"exit {code}, got {out!r} {err!r}")
    code, out, err = cli("--results", str(results_path), "--abs-tol", "nan")
    check("a tolerance that is not finite is a usage error",
          code == 2 and out == [] and "at least 1e-09" in err, f"exit {code}, got {out!r} {err!r}")
code, out, err = cli("--rel-tol", "1e-5")
check("a tolerance without --results is a usage error: the reference is not loosened",
      code == 2 and out == [] and "--results and --traces only" in err, f"exit {code}, got {out!r} {err!r}")
code, out, err = cli("--corpus", str(ROOT / "conformance" / "nowhere"))
check("a corpus directory that does not exist exits 1, not 0",
      code == 1 and "does not exist" in out[0] and "Traceback" not in err, f"got {out!r} {err!r}")

print("== 11. The corpus pins the order of an explicit removal (9.3 rule 6) ==")
def failing_with_removal_phase(phase):
    """Scenario ids that fail when the reference processes removals at `phase`."""
    correct = R.S.PHASE_REMOVE
    R.S.PHASE_REMOVE = phase
    try:
        return {f.split(":")[0] for f in R.run(CORPUS, GENRES)["failures"]}
    finally:
        R.S.PHASE_REMOVE = correct
check("the reference orders removals between applications and executions",
      R.S.PHASE_APPLY < R.S.PHASE_REMOVE < R.S.PHASE_TICK < R.S.PHASE_EXPIRE)
failing = failing_with_removal_phase(R.S.PHASE_APPLY - 0.5)
check("a removal processed before the applications of its instant fails B14 and X19",
      {"B14-instant-at-the-instant-of-removal",
       "X19-application-and-removal-at-one-instant"} <= failing, f"got {sorted(failing)}")
failing = failing_with_removal_phase(R.S.PHASE_TICK + 0.5)
check("a removal processed after the executions of its instant fails P14 and P15",
      {"P14-removal-at-an-execution-instant-prevents-it",
       "P15-removal-at-the-expiry-instant-ends-by-removal"} <= failing, f"got {sorted(failing)}")
check("and the reference is left as it was", R.run(CORPUS, GENRES)["failures"] == [])

print("== 12. No scenario depends on a runtime's time resolution (9.3 rule 7) ==")
closest = []
for scenario in scenarios:
    times = sorted({event.time for event in R.Reference(scenario, GENRES).trace.events})
    closest += [(later - earlier, scenario["id"]) for earlier, later in zip(times, times[1:])]
gap, where = min(closest)
check("two different instants of a scenario are at least 0.01 apart",
      gap >= 0.01, f"{where}: {gap!r}")

print("== 13. Engine parts: written by the format, refused by the reference ==")
ENGINE = ROOT / "conformance" / "engine"
engine = R.load_corpus(ENGINE)
check("the core corpus holds no scenario with an engine part",
      not any(R.engine_parts(s) for s in scenarios))
check("every engine scenario is of series E and uses an engine part",
      bool(engine) and all(s["series"] == "E" and R.engine_parts(s) for s in engine))
parts_seen = {part for s in engine for part in R.engine_parts(s)}
check("the engine scenarios cover every engine part",
      parts_seen == {"several controllers", "an AttributeBased magnitude written inline",
                     "ability activation", "an `active` check",
                     "an AttributeBased Duration written inline", "a scene", "a `move` entry",
                     "a region evaluation"}, f"got {sorted(parts_seen)}")
check("an AttributeBased Duration written inline is an engine part, a curve Duration is not",
      R.engine_parts({"world": {"effects": [{"Duration": {"Type": "AttributeBased",
                                                          "BackingAttribute": "Focus"}}]},
                      "timeline": [], "expect": []}) == ["an AttributeBased Duration written inline"]
      and R.engine_parts({"world": {"effects": [{"Duration": {"Type": "ScalableFloat",
                                                              "Curve": "C"}}]},
                          "timeline": [], "expect": []}) == [])
check("the reference refuses an AttributeBased Duration by name",
      any("E13" in f and "an AttributeBased Duration written inline" in f
          for f in R.run(ENGINE, GENRES)["failures"]))
refused = R.run(ENGINE, GENRES)
check("the reference refuses every engine scenario, by the parts it uses",
      refused["checks"] == 0 and len(refused["failures"]) == len(engine)
      and all("does not run" in f and "--results" in f for f in refused["failures"])
      and any("several controllers" in f for f in refused["failures"])
      and any("ability activation" in f for f in refused["failures"]),
      f"got {refused['failures'][:2]!r}")
code, out, err = cli("--corpus", str(ENGINE))
check("so the engine corpus without --results exits 1, with a summary that counts series E",
      code == 1 and "FAILED" in out[-1] and f"E:{len(engine)}" in out[-1], f"got {out[-1:]!r}")

def echo(scenario):
    """The observations of a runtime that agrees with every expectation."""
    keys = ("current", "base", "tags", "all_tags", "count", "outcome", "sequence",
            "affordable", "active", "loaded")
    return [{k: e[k] for k in keys if k in e} for e in scenario["expect"]]
agreeing = json.loads(json.dumps({s["id"]: echo(s) for s in engine}))
agreed = R.run(ENGINE, GENRES, agreeing)
check("a runtime's observations of the engine corpus are compared without the reference",
      agreed["failures"] == [] and agreed["checks"] == sum(len(s["expect"]) for s in engine),
      f"got {agreed['failures'][:2]!r}")
def engine_results(change):
    results = copy.deepcopy(agreeing)
    change(results)
    return "\n".join(R.run(ENGINE, GENRES, results)["failures"])
def observation(results, scenario_id, kind):
    scenario = next(s for s in engine if s["id"] == scenario_id)
    return next(o for e, o in zip(scenario["expect"], results[scenario_id]) if e["check"] == kind)
NITRO = "E03-activation-pays-the-cost-and-starts-the-cooldown"
DUEL = "E04-ability-hits-the-target-it-was-given"
check("a wrong activation outcome fails",
      "outcome: expected" in engine_results(
          lambda r: observation(r, NITRO, "activation").update({"outcome": "activated"})))
check("a wrong `active` answer fails",
      "active: expected" in engine_results(
          lambda r: observation(r, NITRO, "active").update({"active": True})))
check("an `active` answer that is a number, not a boolean, fails",
      "active: expected" in engine_results(
          lambda r: observation(r, NITRO, "active").update({"active": 0})))
check("a wrong value on a named controller fails",
      "current.WeaponDamage: expected 18" in engine_results(
          lambda r: observation(r, DUEL, "state")["current"].update({"WeaponDamage": 10.0})))

def engine_broken(mutate):
    """As `broken`, on a copy of the engine corpus beside a copy of the core one."""
    with tempfile.TemporaryDirectory(prefix="ugas-engine-") as tmp:
        corpus = Path(tmp) / "conformance" / "engine"
        shutil.copytree(ENGINE, corpus)
        mutate(corpus)
        try:
            return R.run(corpus, GENRES, copy.deepcopy(agreeing))["failures"]
        except R.CorpusError as exc:
            return str(exc).splitlines()
def expect_engine_failure(label, scenario_id, change, *needles):
    problems = engine_broken(edit(scenario_id, change))
    text = "\n".join(problems)
    check(label, bool(problems) and all(n in text for n in needles), f"got {problems[:3]!r}")
check("an untouched copy of the engine corpus loads", engine_broken(lambda corpus: None) == [])
BOLT = "E01-source-attribute-scales-an-instant"
expect_engine_failure("with several controllers an application must name its target",
                      BOLT, lambda s: s["timeline"][1].pop("target"), "timeline/1")
expect_engine_failure("and a state check must name its controller",
                      BOLT, lambda s: s["expect"][1].pop("controller"), "expect/1")
expect_engine_failure("a controller entry needs an id",
                      BOLT, lambda s: s["world"]["controllers"][0].pop("id"),
                      "world/controllers/0", "'id' is a required property")
expect_engine_failure("one controller is not several",
                      BOLT, lambda s: s["world"]["controllers"].pop(), "world/controllers")
expect_engine_failure("`controllers` and `attributes` do not go together",
                      BOLT, lambda s: s["world"].update({"attributes": [{"Name": "A", "BaseValue": 1}]}),
                      "world")
expect_engine_failure("an inline scenario cannot activate an ability",
                      BOLT, lambda s: s["timeline"].append({"at": 3.5, "activate": "GA_X", "controller": "mage"}),
                      "timeline/3")
expect_engine_failure("an inline AttributeBased magnitude is closed",
                      BOLT, lambda s: s["world"]["effects"][0]["Modifiers"][0]["Magnitude"].update({"Curve": "C"}),
                      "world/effects/0/Modifiers/0/Magnitude")
expect_engine_failure("and it is AttributeBased, not another type",
                      BOLT, lambda s: s["world"]["effects"][0]["Modifiers"][0]["Magnitude"].update({"Type": "SetByCaller"}),
                      "world/effects/0/Modifiers/0/Magnitude")
expect_engine_failure("a source that is not a declared controller",
                      BOLT, lambda s: s["timeline"][0].update({"source": "wizard"}),
                      "source names unknown controller 'wizard'")
expect_engine_failure("a check on a controller that is not declared",
                      BOLT, lambda s: s["expect"][1].update({"controller": "wizard"}),
                      "controller names unknown controller 'wizard'")
expect_engine_failure("two controllers with one id",
                      BOLT, lambda s: s["world"]["controllers"][1].update({"id": "mage"}),
                      "duplicate controller id 'mage'")
expect_engine_failure("an entry is an application or an activation, not both",
                      NITRO, lambda s: s["timeline"][0].update({"apply": "GE_NitroCost"}), "timeline/0")
expect_engine_failure("an activation has no remove_at",
                      NITRO, lambda s: s["timeline"][0].update({"remove_at": 1}), "timeline/0")
expect_engine_failure("an application has no cancel_at",
                      NITRO, lambda s: s["timeline"][1].update({"cancel_at": 2}), "timeline/1")
expect_engine_failure("a cancellation before its own activation",
                      NITRO, lambda s: s["timeline"][2].update({"cancel_at": 1}),
                      "cancel_at is before the entry's own time")
expect_engine_failure("with one controller nothing names a controller",
                      NITRO, lambda s: s["timeline"][0].update({"controller": "car"}), "timeline/0")
expect_engine_failure("an activation outcome is activated or rejected",
                      NITRO, lambda s: s["expect"][1].update({"outcome": "blocked"}), "expect/1")
expect_engine_failure("an activation check must point at an activation",
                      NITRO, lambda s: s["timeline"][1].update({"id": "phase"})
                      or s["expect"][1].update({"id": "phase"}),
                      "is not the id of an `activate` entry")
expect_engine_failure("a moment that names no timeline entry",
                      NITRO, lambda s: s["expect"][2].update({"after": "nowhere"}),
                      "after names unknown timeline id 'nowhere'")
expect_engine_failure("pack controllers replace the single controller",
                      DUEL, lambda s: s["pack"].update({"controller": "GC_PlayerCharacter"}), "pack")
expect_engine_failure("a position is x, y, z",
                      DUEL, lambda s: s["pack"]["controllers"][0].update({"position": [0, 0]}),
                      "pack/controllers/0/position")
def not_engine(scenario):
    scenario["timeline"] = [e for e in scenario["timeline"] if "apply" in e]
    scenario["expect"] = [e for e in scenario["expect"] if e["check"] in ("affordable", "events")]
expect_engine_failure("series E is only for what the reference does not run",
                      NITRO, not_engine, "the reference implementation does not run, and it runs this one")
def two_controllers(scenario):
    scenario["world"] = {"controllers": [
        {"id": "a", "attributes": scenario["world"]["attributes"]},
        {"id": "b", "attributes": scenario["world"]["attributes"]}],
        "effects": scenario["world"]["effects"]}
    for entry in scenario["timeline"]:
        entry["target"] = "a"
    for entry in scenario["expect"]:
        entry["controller"] = "a"
expect_failure("and no other series may use an engine part",
               edit("C01-spec-worked-example", two_controllers),
               "several controllers", "only series E may")
expect_failure("a core scenario with one controller cannot name a target",
               edit("C01-spec-worked-example", lambda s: s["timeline"][0].update({"target": "a"})),
               "timeline/0")
try:
    R.Reference(engine[0], GENRES)
    refused_directly = ""
except R.CorpusError as exc:
    refused_directly = str(exc)
check("the reference refuses an engine scenario handed to it directly (the authoring grader's path)",
      "does not run several controllers" in refused_directly, f"got {refused_directly!r}")


print("\n== 14. run traces ==")
import copy  # noqa: E402

traces = R.reference_traces(CORPUS, GENRES)
validator = R.trace_validator()
check("the reference writes a trace for every scenario it runs",
      len(traces) == len([s for s in R.load_corpus(CORPUS)]) and len(traces) > 0)
check("every reference trace matches trace.schema.json",
      all(not list(validator.iter_errors(t)) for t in traces.values()))
check("a reference trace is the same run as itself",
      all(not R.compare_traces(t, copy.deepcopy(t)) for t in traces.values()))
P01 = traces["P01-duration-over-period-executions"]
check("a trace holds the events in order with the state after each",
      [(e["at"], e["event"]) for e in P01["events"][:3]]
      == [(0, "applied"), (1, "executed"), (2, "executed")]
      and P01["events"][1]["state"]["base"]["Health"] == 95
      and P01["initial"]["base"]["Health"] == 100)
check("only the event a timeline entry caused directly names it",
      P01["events"][0].get("timeline") == 0 and "timeline" not in P01["events"][1])
OWNED = next((t for t in traces.values() if t["initial"]["tags"]), None)
check("owned tags are in the initial state, without an event of their own",
      OWNED is not None and all(e["effect"] != R.OWNED_TAGS_EFFECT
                                for t in traces.values() for e in t["events"]))


def trace_problems(mutate, source=P01):
    changed = copy.deepcopy(source)
    mutate(changed)
    errors = list(validator.iter_errors(changed))
    # Traces are compared only once they match the schema, as `check_traces` does.
    return errors, ([] if errors else R.compare_traces(source, changed))


def expect_trace_difference(label, mutate, needle):
    _, problems = trace_problems(mutate)
    check(f"a trace differs when {label}", any(needle in p for p in problems),
          f"got {problems}")


expect_trace_difference("a value is off",
                        lambda t: t["events"][1]["state"]["base"].update({"Health": 94.9}),
                        "base Health is 94.9")
_, tiny = trace_problems(lambda t: t["events"][1]["state"]["base"].update({"Health": 95 + 1e-12}))
check("a difference within the tolerance is the same run", tiny == [], f"got {tiny}")
expect_trace_difference("an event is missing",
                        lambda t: t["events"].pop(), "event(s), expected")
expect_trace_difference("two events are in another order",
                        lambda t: t["events"].__setitem__(slice(0, 2), t["events"][1::-1]),
                        "events[0]")
expect_trace_difference("an event is late",
                        lambda t: t["events"][1].update({"at": 1.5}), "at 1.5")
expect_trace_difference("a tag count is off",
                        lambda t: t["events"][1]["state"]["tags"].update({"State.X": 1}),
                        "tags are")
expect_trace_difference("an attribute is missing from a state",
                        lambda t: t["events"][1]["state"]["current"].pop("Health"),
                        "current holds []")
expect_trace_difference("the initial state differs",
                        lambda t: t["initial"]["base"].update({"Health": 1}), "initial:")
expect_trace_difference("the timeline entry is not named",
                        lambda t: t["events"][0].pop("timeline"), "timeline is None")


def expect_invalid_trace(label, mutate):
    errors, _ = trace_problems(mutate)
    check(f"the trace schema rejects {label}", bool(errors))


expect_invalid_trace("an event without a state", lambda t: t["events"][0].pop("state"))
expect_invalid_trace("an unknown event name", lambda t: t["events"][0].update({"event": "ticked"}))
expect_invalid_trace("an ability event name on an effect",
                     lambda t: t["events"][0].update({"event": "activated"}))
expect_invalid_trace("an event with both an effect and an ability",
                     lambda t: t["events"][0].update({"ability": "GA_X"}))
expect_invalid_trace("a tag held zero times",
                     lambda t: t["events"][0]["state"]["tags"].update({"State.X": 0}))
expect_invalid_trace("a controller named in a one-controller trace",
                     lambda t: t["events"][0].update({"controller": "hero"}))
SEVERAL = {
    "scenario": "E00-example", "duration": 1,
    "initial_states": {"a": P01["initial"], "b": P01["initial"]},
    "events": [
        {"at": 0, "event": "applied", "effect": "GE_Cost", "timeline": 0, "controller": "a",
         "states": {"a": P01["initial"], "b": P01["initial"]}},
        {"at": 0, "event": "activated", "ability": "GA_X", "timeline": 0, "controller": "a",
         "states": {"a": P01["initial"], "b": P01["initial"]}},
        {"at": 1, "event": "ended", "ability": "GA_X", "controller": "a",
         "states": {"a": P01["initial"], "b": P01["initial"]}}]}
check("the trace schema accepts several controllers and ability events",
      not list(validator.iter_errors(SEVERAL)),
      f"got {[e.message for e in validator.iter_errors(SEVERAL)][:2]}")
no_controller = copy.deepcopy(SEVERAL)
del no_controller["events"][0]["controller"]
check("with several controllers every event names one",
      bool(list(validator.iter_errors(no_controller))))

with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "traces"
    written = R.write_traces(out, CORPUS, GENRES)
    outcome = R.check_traces(out, CORPUS, GENRES)
    check("written reference traces compare clean",
          written == len(traces) and outcome["failures"] == []
          and outcome["traces"] == written, f"got {outcome['failures'][:2]}")
    victim = out / "P01-duration-over-period-executions.trace.json"
    doc = json.loads(victim.read_text(encoding="utf-8"))
    doc["events"][2]["state"]["current"]["Health"] = 0
    victim.write_text(json.dumps(doc), encoding="utf-8")
    (out / "C01-spec-worked-example.trace.json").unlink()
    (out / "notes.txt").write_text("x", encoding="utf-8")
    failures = R.check_traces(out, CORPUS, GENRES)["failures"]
    check("a wrong trace is reported by scenario and event",
          any(f.startswith("P01-duration-over-period-executions: trace: events[2]")
              for f in failures), f"got {failures[:3]}")
    check("a missing trace is reported",
          any("C01-spec-worked-example: no trace" in f for f in failures))
    check("a stray file in the trace directory is reported",
          any(f.startswith("notes.txt") for f in failures))

print("== 15. Levels and curves (series M) ==")
DAMAGE = [{"In": 1, "Out": 25}, {"In": 5, "Out": 60}, {"In": 10, "Out": 90}]
check("a curve is linear between two points and flat outside them",
      [R.curve_value(DAMAGE, x) for x in (0, 1, 3, 5, 7, 10, 40)]
      == [25.0, 25.0, 42.5, 60.0, 72.0, 90.0, 90.0],
      str([R.curve_value(DAMAGE, x) for x in (0, 1, 3, 5, 7, 10, 40)]))
check("a curve with one point is a constant",
      [R.curve_value([{"In": 4, "Out": 7}], x) for x in (1, 4, 20)] == [7.0, 7.0, 7.0])
check("a curve out of order, and every curve of a repeated name, resolves nothing",
      sorted(R.usable_curves([
          {"Name": "Good", "Points": DAMAGE},
          {"Name": "Falling", "Points": [{"In": 5, "Out": 1}, {"In": 1, "Out": 2}]},
          {"Name": "Level", "Points": [{"In": 1, "Out": 1}, {"In": 1, "Out": 2}]},
          {"Name": "Twice", "Points": [{"In": 1, "Out": 3}]},
          {"Name": "Twice", "Points": [{"In": 1, "Out": 4}]}])) == ["Good"])
check("a pack magnitude that reads a curve is kept, with its Value",
      R.scalar_magnitude({"Type": "ScalableFloat", "Value": 2, "Curve": "C",
                          "CurveInput": "Level"}, "x")
      == {"Type": "ScalableFloat", "Value": 2, "Curve": "C"}
      and R.scalar_magnitude({"Type": "ScalableFloat", "Value": 2}, "x") == 2.0)
try:
    R.scalar_magnitude({"Type": "SetByCaller", "DataTag": "Data.X"}, "x")
    refused = False
except R.CorpusError:
    refused = True
check("a pack magnitude of another type is still refused", refused)

M01, M09, M11, M12 = ("M01-curve-at-a-point", "M09-merge-takes-the-latest-level",
                      "M11-unresolved-curve-fails-the-application",
                      "M12-a-refused-curve-resolves-nothing")
expect_failure("the level of an application decides the magnitude",
               edit(M01, lambda s: s["timeline"][1].pop("level")),
               "base.Health: expected 115, got 150.0")
expect_failure("a merge at another level changes the magnitude",
               edit(M09, lambda s: s["timeline"][2].update({"level": 3})),
               "current.Power: expected 120, got 130.0")
expect_failure("a curve the world holds is resolved (the failure in M11 is the missing curve)",
               edit(M11, lambda s: s["world"]["curves"].append(
                   {"Name": "NoSuchCurve", "Points": [{"In": 1, "Out": 1}]})),
               "outcome: expected 'rejected', got 'applied'")
expect_failure("points in ascending order are accepted (the failure in M12 is their order)",
               edit(M12, lambda s: s["world"]["curves"][0]["Points"].reverse()),
               "outcome: expected 'rejected', got 'applied'")
expect_failure("a level is a whole number",
               edit(M01, lambda s: s["timeline"][1].update({"level": 2.5})), "timeline/1/level")
expect_failure("a level is at least 1",
               edit(M01, lambda s: s["timeline"][1].update({"level": 0})), "timeline/1/level")
expect_failure("a curve magnitude is closed",
               edit(M01, lambda s: s["world"]["effects"][0]["Modifiers"][0]["Magnitude"]
                    .update({"CurveInput": "Level"})),
               "world/effects/0/Modifiers/0/Magnitude")
expect_failure("a curve magnitude names a curve",
               edit(M01, lambda s: s["world"]["effects"][0]["Modifiers"][0]["Magnitude"]
                    .pop("Curve")),
               "world/effects/0/Modifiers/0/Magnitude")
expect_failure("a curve point is written In and Out",
               edit(M01, lambda s: s["world"]["curves"][0]["Points"][0].update({"X": 1})),
               "world/curves/0/Points/0")
expect_failure("a static Duration is still greater than zero",
               edit("X05-merge-end-is-the-latest",
                    lambda s: s["world"]["effects"][0].update({"Duration": 0})),
               "world/effects/0/Duration")
expect_engine_failure("an activation has no level",
                      NITRO, lambda s: s["timeline"][0].update({"level": 2}), "timeline/0")

def curve_in_a_pack(level):
    """G16 on a copy of the combat pack whose block reads a curve: -0.5 at level 1,
    -0.25 at level 3. Returns the run's failures."""
    with tempfile.TemporaryDirectory(prefix="ugas-core-") as tmp:
        corpus = Path(tmp) / "conformance" / "core"
        shutil.copytree(CORPUS, corpus)
        for name in list(json.loads((corpus / "manifest.json").read_text())["scenarios"]):
            if name != "G16-combat-block-slows-movement":
                (corpus / f"{name}.json").unlink()
        (corpus / "manifest.json").write_text(
            json.dumps({"scenarios": ["G16-combat-block-slows-movement"]}), encoding="utf-8")
        entities = Path(tmp) / "genres" / "combat" / "entities"
        shutil.copytree(GENRES / "combat", entities.parent)
        path = entities / "effect_blocking.yaml"
        text = path.read_text(encoding="utf-8")
        line = next(l for l in text.splitlines() if l.strip() == "Value: -0.5")
        indent = line[:len(line) - len(line.lstrip())]
        path.write_text(text.replace(line, f"{indent}Value: -1.0\n{indent}Curve: BlockByLevel"),
                        encoding="utf-8")
        (entities / "curves.yaml").write_text(
            "$schema: https://ugas.jbltx.com/0/schemas/curve.json\nName: BlockByLevel\n"
            "Points:\n  - {In: 1, Out: 0.5}\n  - {In: 3, Out: 0.25}\n", encoding="utf-8")
        scenario = read(corpus, "G16-combat-block-slows-movement")
        for step in scenario["timeline"]:
            if level is not None:
                step["level"] = level
        write(corpus, scenario)
        return R.run(corpus)["failures"]
check("a pack's curve entities are the world's curves (level 1 gives the shipped numbers)",
      curve_in_a_pack(None) == [], f"got {curve_in_a_pack(None)[:2]!r}")
check("and a pack application at another level reads the curve there",
      any("current.MoveSpeed: expected 250, got 375.0" in f for f in curve_in_a_pack(3)),
      f"got {curve_in_a_pack(3)[:2]!r}")

print("== 16. Scenes, regions and movement ==")
SWAMP = "E23-a-region-applies-on-entry-and-removes-its-own-instance-on-exit"
FILTER = "E25-a-filter-reads-tags-granted-earlier-in-the-evaluation"
REFUSED = "E22-an-override-on-an-unregistered-attribute-refuses-the-scene"
LANES = "E32-a-region-filter-requires-and-excludes-tags"
DUELSCENE = "E17-placements-are-the-controllers"
TRACK = "E36-racing-test-track"
by_id = {s["id"]: s for s in engine}
check("the reference refuses a scene, a move and a region evaluation by name",
      R.engine_parts(by_id[SWAMP]) == ["a scene", "a `move` entry", "a region evaluation"]
      and any("a scene" in f for f in R.run(ENGINE, GENRES)["failures"]))
check("a scene check is compared: loaded false passes",
      R.compare({"check": "scene", "loaded": False}, {"loaded": False}) == [])
check("and a scene the runtime loaded fails it",
      "loaded: expected False" in engine_results(
          lambda r: observation(r, REFUSED, "scene").update({"loaded": True})))
check("as does an answer that is not a boolean",
      R.compare({"check": "scene", "loaded": False}, {"loaded": 0}) != [])

# The schema: what the format's scene leaves out, and where a scene may be.
expect_engine_failure("a scene in the format has no Extends",
                      SWAMP, lambda s: s["world"]["scene"].update({"Extends": ["Base"]}), "world/scene")
expect_engine_failure("no SpawnPoints",
                      SWAMP, lambda s: s["world"]["scene"].update({"SpawnPoints": []}), "world/scene")
expect_engine_failure("a placement has no PlayerIndex",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][0].update({"PlayerIndex": 0}),
                      "world/scene/Placements/0")
expect_engine_failure("nor Enabled",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][0].update({"Enabled": True}),
                      "world/scene/Placements/0")
expect_engine_failure("a placement needs an InstanceId",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][0].pop("InstanceId"),
                      "world/scene/Placements/0")
expect_engine_failure("that is a handle",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][0].update({"InstanceId": "Inside"}),
                      "world/scene/Placements/0/InstanceId")
expect_engine_failure("a scene has at least one placement",
                      SWAMP, lambda s: s["world"]["scene"].update({"Placements": []}),
                      "world/scene/Placements")
expect_engine_failure("a region filter has no Affiliation",
                      LANES, lambda s: s["world"]["scene"]["Regions"][0]["Filter"].update({"Affiliation": "Hostile"}),
                      "world/scene/Regions/0/Filter")
expect_engine_failure("a region applies an effect or grants a tag",
                      SWAMP, lambda s: [s["world"]["scene"]["Regions"][0].pop(k)
                                        for k in ("AppliedEffects", "GrantedTags")],
                      "world/scene/Regions/0")
expect_engine_failure("a sphere has a radius",
                      SWAMP, lambda s: s["world"]["scene"]["Regions"][0].pop("Radius"),
                      "world/scene/Regions/0")
expect_engine_failure("a box has no negative half extent",
                      "E35-a-box-follows-its-orientation",
                      lambda s: s["world"]["scene"]["Regions"][0].update({"HalfExtents": [10, -1, 1]}),
                      "world/scene/Regions/0/HalfExtents/1")
expect_engine_failure("a scene needs configurations",
                      SWAMP, lambda s: s["world"].pop("configurations"), "world")
expect_engine_failure("a scene does not go with controllers",
                      SWAMP, lambda s: s["world"].update({"controllers": [
                          {"id": "x", "attributes": [{"Name": "A", "BaseValue": 1}]},
                          {"id": "y", "attributes": [{"Name": "A", "BaseValue": 1}]}]}), "world")
expect_engine_failure("configurations need a scene",
                      "E01-source-attribute-scales-an-instant",
                      lambda s: s["world"].update({"configurations": [
                          {"name": "C", "attributes": [{"Name": "A", "BaseValue": 1}]}]}), "world")
expect_engine_failure("a pack scene does not go with pack controllers",
                      TRACK, lambda s: s["pack"].update({"controllers": [
                          {"id": "a", "controller": "GC_PlayerVehicle"},
                          {"id": "b", "controller": "GC_PlayerVehicle"}]}), "pack")
expect_engine_failure("with a scene an application names its target",
                      SWAMP, lambda s: s["timeline"][2].pop("target"), "timeline/2")
expect_engine_failure("a move is a move and nothing else",
                      SWAMP, lambda s: s["timeline"][0].update({"apply": "Slow"}), "timeline/0")
expect_engine_failure("a move goes to x, y, z",
                      SWAMP, lambda s: s["timeline"][0].update({"to": [1, 2]}), "timeline/0")
expect_engine_failure("an evaluation evaluates regions",
                      SWAMP, lambda s: s["timeline"][1].update({"evaluate": "anchors"}), "timeline/1")
expect_engine_failure("an evaluation has no target",
                      SWAMP, lambda s: s["timeline"][1].update({"target": "walker"}), "timeline/1")
expect_engine_failure("a scenario without a scene evaluates no regions",
                      DUEL, lambda s: s["timeline"].append({"at": 2, "evaluate": "regions"}), "timeline/3")
expect_engine_failure("and has no scene check",
                      DUEL, lambda s: s["expect"].append({"check": "scene", "loaded": False}), "expect/11")
expect_engine_failure("a single-controller scenario moves nothing",
                      NITRO, lambda s: s["timeline"].append({"at": 2, "move": "car", "to": [1, 0, 0]}),
                      "timeline/")
check("several controllers with positions may move without a scene",
      not R.engine_problems({**by_id[DUEL], "timeline": by_id[DUEL]["timeline"] + [
          {"at": 2, "move": "rival", "to": [3, 0, 0]}]}))

# The runner: names, handles and the writing rules.
expect_engine_failure("a placement names a configuration of the world",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][0].update({"Controller": "Runner"}),
                      "placement 'inside' names unknown configuration 'Runner'")
expect_engine_failure("a startup effect names an effect of the world",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][0].update({"StartupEffects": ["Haste"]}),
                      "placement 'inside' names unknown effect 'Haste'")
expect_engine_failure("a region names effects of the world",
                      SWAMP, lambda s: s["world"]["scene"]["Regions"][0].update({"AppliedEffects": ["Mire"]}),
                      "region 'Swamp' names unknown effect 'Mire'")
expect_engine_failure("a configuration names effects of the world",
                      SWAMP, lambda s: s["world"]["configurations"][0].update({"active_effects": ["Mire"]}),
                      "configuration 'Walker' names unknown effect 'Mire'")
expect_engine_failure("a pack scene's placement names a configuration of the pack",
                      DUELSCENE, lambda s: s["pack"]["scene"]["Placements"][0].update({"Controller": "GC_Nobody"}),
                      "placement 'hero' names unknown configuration 'GC_Nobody'")
expect_engine_failure("two placements with one InstanceId",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][1].update({"InstanceId": "inside"}),
                      "duplicate controller id 'inside'")
expect_engine_failure("a check names a placement",
                      SWAMP, lambda s: s["expect"][0].update({"controller": "outside"}),
                      "controller names unknown controller 'outside'")
expect_engine_failure("a move names a placement",
                      SWAMP, lambda s: s["timeline"][0].update({"move": "runner"}),
                      "move names unknown controller 'runner'")
expect_engine_failure("a move names a placement that has a position",
                      SWAMP, lambda s: s["world"]["scene"]["Placements"][1].pop("Position"),
                      "moves 'walker', which has no position")
expect_engine_failure("the last move of an instant is followed by an evaluation",
                      SWAMP, lambda s: s["timeline"].pop(1),
                      "the last `move` at t=1 is not followed by an `evaluate` at that instant")
expect_engine_failure("an evaluation before the move does not count",
                      SWAMP, lambda s: s["timeline"].__setitem__(slice(0, 2), s["timeline"][1::-1]),
                      "the last `move` at t=1 is not followed")
expect_engine_failure("an evaluation at another instant does not count",
                      SWAMP, lambda s: s["timeline"][1].update({"at": 1.5}),
                      "the last `move` at t=1 is not followed")
expect_engine_failure("a scene check stands alone",
                      REFUSED, lambda s: s["expect"].append(
                          {"check": "state", "controller": "first", "at": 0, "current": {"Health": 100}}),
                      "a `scene` check stands alone")
expect_engine_failure("with an empty timeline",
                      REFUSED, lambda s: s["timeline"].append({"at": 0, "apply": "X", "target": "first"}),
                      "a `scene` check stands alone")
expect_engine_failure("and duration 0",
                      REFUSED, lambda s: s.update({"duration": 1}), "a `scene` check stands alone")
expect_engine_failure("an after on an evaluation names an entry",
                      FILTER, lambda s: s["expect"][0].update({"at": None}) or s["expect"][0].pop("at")
                      or s["expect"][0].update({"after": "nothing"}),
                      "after names unknown timeline id 'nothing'")


def scene_problems(change):
    """`engine_problems` of the racing track scenario on a copy of the racing pack
    whose shipped scene is rewritten by `change(document)`."""
    with tempfile.TemporaryDirectory(prefix="ugas-scene-") as tmp:
        genres = Path(tmp) / "genres"
        shutil.copytree(GENRES / "racing", genres / "racing")
        path = genres / "racing" / "entities" / "scene_test_track.yaml"
        import yaml
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        change(document)
        path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
        return R.engine_problems(by_id[TRACK], genres)


check("the shipped scene a pack scenario names is read and accepted",
      R.engine_problems(by_id[TRACK], GENRES) == [] and scene_problems(lambda d: None) == [])
check("a pack scene that extends another is refused",
      any("extends another scene" in p for p in scene_problems(lambda d: d.update({"Extends": ["Base"]}))))
check("a disabled placement in a pack scene is refused",
      any("is disabled" in p for p in scene_problems(
          lambda d: d["Placements"][0].update({"Enabled": False}))))
check("an enabled one is accepted",
      scene_problems(lambda d: d["Placements"][0].update({"Enabled": True})) == [])
check("a pack scene placement without an InstanceId is refused",
      any("has no InstanceId that is a handle" in p for p in scene_problems(
          lambda d: d["Placements"][0].pop("InstanceId"))))
check("as is one whose InstanceId is not a handle",
      any("has no InstanceId that is a handle" in p for p in scene_problems(
          lambda d: d["Placements"][0].update({"InstanceId": "Player Car"}))))
check("a pack scene's region names an effect of the pack",
      any("region 'MudPatch' names unknown effect 'GE_Biome_Tar'" in p for p in scene_problems(
          lambda d: d["Regions"][1].update({"AppliedEffects": ["GE_Biome_Tar"]}))))
expect_engine_failure("a pack scenario names a scene of the pack",
                      TRACK, lambda s: s["pack"].update({"scene": "NoTrack"}),
                      "pack 'racing' has no scene named 'NoTrack'")

# Parity: an inline scene of the format is a valid scene entity.
import yaml  # noqa: E402
from jsonschema import Draft7Validator  # noqa: E402
SCENE_SCHEMA = Draft7Validator(yaml.safe_load((ROOT / "schemas" / "scene.yaml").read_text(encoding="utf-8")))
inline = [(s["id"], s.get("world", s.get("pack", {})).get("scene")) for s in engine]
inline = [(i, scene) for i, scene in inline if isinstance(scene, dict)]
problems = [f"{i}: {e.message}" for i, scene in inline for e in SCENE_SCHEMA.iter_errors(scene)]
check("every inline scene of the corpus is a valid scene entity (schemas/scene.yaml)",
      len(inline) >= 19 and problems == [], f"got {len(inline)} scenes, {problems[:3]}")
check("and the parity test bites: a scene without Placements is not one",
      bool(list(SCENE_SCHEMA.iter_errors({"Name": "S"}))))

# Traces of a scene scenario.
STATE = {"current": {"Armor": 10}, "base": {"Armor": 10}, "tags": {"Unit": 1},
         "position": [0, 0, 0], "regions": []}
INSIDE = {**STATE, "position": [10, 0, 0], "tags": {"Unit": 1, "Zone.Swamp": 1}, "regions": ["Swamp"]}
SCENE_TRACE = {
    "scenario": "E00-example", "duration": 1,
    "initial_states": {"walker": STATE},
    "events": [
        {"at": 1, "event": "moved", "timeline": 0, "controller": "walker",
         "states": {"walker": {**STATE, "position": [10, 0, 0]}}},
        {"at": 1, "event": "applied", "effect": "Slow", "timeline": 1, "controller": "walker",
         "states": {"walker": {**STATE, "position": [10, 0, 0]}}},
        {"at": 1, "event": "entered", "region": "Swamp", "timeline": 1, "controller": "walker",
         "states": {"walker": INSIDE}},
        {"at": 1, "event": "left", "region": "Swamp", "timeline": 1, "controller": "walker",
         "states": {"walker": STATE}}]}
check("the trace schema accepts one placement, positions, regions and region events",
      not list(validator.iter_errors(SCENE_TRACE)),
      f"got {[e.message for e in validator.iter_errors(SCENE_TRACE)][:2]}")


def scene_trace_invalid(change):
    changed = copy.deepcopy(SCENE_TRACE)
    change(changed)
    return bool(list(validator.iter_errors(changed)))


check("the trace schema rejects an entry without its region",
      scene_trace_invalid(lambda t: t["events"][2].pop("region")))
check("a region on an effect event",
      scene_trace_invalid(lambda t: t["events"][1].update({"region": "Swamp"})))
check("an effect on a move",
      scene_trace_invalid(lambda t: t["events"][0].update({"effect": "Slow"})))
check("a region event named like an effect event",
      scene_trace_invalid(lambda t: t["events"][2].update({"event": "applied"})))
check("a position that is not x, y, z",
      scene_trace_invalid(lambda t: t["events"][0]["states"]["walker"].update({"position": [1, 2]})))
check("a region listed twice",
      scene_trace_invalid(lambda t: t["events"][2]["states"]["walker"].update({"regions": ["Swamp", "Swamp"]})))

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
