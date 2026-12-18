#!/usr/bin/env python3
"""Validate and execute the core behavioural conformance corpus (`conformance/core/`).

Each scenario is one JSON file: a world (attributes and effects on a single
Gameplay Controller, written inline or loaded from a genre pack's real entity
files), a timeline of effect applications, and expectations — Current and Base
Values, tag counts, execution counts, application outcomes, cost affordability.
The format is described in `conformance/core/README.md` and pinned by
`conformance/core/format.schema.json`.

The format also writes what only a full runtime executes: several controllers,
an `AttributeBased` magnitude written inline, ability activation, a scene with
its regions, moves and region evaluations. Those are the
scenarios of series E, kept in `conformance/engine/`. The reference
implementation refuses each of them by name; they are checked with `--results`.

Run from anywhere:

    python scripts/run_core_conformance.py
    python scripts/run_core_conformance.py --results observed.json
    python scripts/run_core_conformance.py --results observed.json --rel-tol 1e-5 --abs-tol 1e-5
    python scripts/run_core_conformance.py --corpus conformance/engine --results observed.json

Without `--results` the scenarios are executed by the reference implementation,
the simulator bundled with the `ugas-schema-author` skill. With `--results` the
expectations are compared against observations produced by another runtime:
`{scenario_id: [observation, ...]}`, one observation per entry of the scenario's
`expect` list, in order (see "Consuming the corpus" in the README). `--rel-tol`
and `--abs-tol` loosen the number comparison for a runtime that computes in single
precision; the summary line then states the tolerance the result was obtained at.

Expectations are authored by hand from the specification. This runner never
writes them.

Exit status: 0 when every scenario passes, 1 otherwise (2 for a usage error). The
last line printed is a one-line summary.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft7Validator

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CORPUS = ROOT / "conformance" / "core"

# The reference implementation. A one-way import: `scripts/` reads the skill's
# simulator, the skill never imports from `scripts/`.
sys.path.insert(0, str(ROOT / ".claude" / "skills" / "ugas-schema-author" / "scripts"))
import simulate as S  # noqa: E402

# Two numbers are equal when they differ by at most 1e-9 absolutely or 1e-9
# relatively, whichever is larger. Every expected value in the corpus is a short
# decimal; the tolerance only absorbs binary floating-point residue (1.0 x 1.1 x
# 0.4 is 0.44000000000000006). Counts, outcomes and booleans compare exactly.
# These are the corpus's own tolerances: the reference implementation is always
# held to them, and `--results` can only loosen them (`--rel-tol`, `--abs-tol`).
REL_TOL = 1e-9
ABS_TOL = 1e-9

# Files of the corpus directory that are not scenarios.
SUPPORT_FILES = frozenset({"README.md", "format.schema.json", "manifest.json",
                           "trace.schema.json"})
FORMAT_SCHEMA = "format.schema.json"
TRACE_SCHEMA = "trace.schema.json"
# The series the reference implementation runs, and the one it does not.
SERIES = "CBPXTMG"
ENGINE_SERIES = "E"

# The name of the generated effect that holds a controller's `OwnedTags` (§9.7).
OWNED_TAGS_EFFECT = "<OwnedTags>"
# The simulator has no application that fails for its magnitudes. An application
# whose curve cannot be resolved (§9.4.2) is given this required tag, which no
# controller holds, so it fails as §9.1 says: rejected, and nothing changes.
UNRESOLVED_CURVE_TAG = "Reference.UnresolvedCurve"

# Simulator event kind -> the corpus's vocabulary.
EVENT_NAMES = {
    "apply": "applied", "tick": "executed", "expire": "expired",
    "remove": "removed", "merge": "merged", "queued": "queued",
    "rejected": "rejected",
}


class CorpusError(Exception):
    """The corpus itself is malformed: a scenario, the manifest or a pack file."""


# ----------------------------------------------------------------------- loading
def load_json(path: Path):
    """Parse JSON strictly: no duplicate keys, no NaN / Infinity."""
    def pairs(items):
        seen = {}
        for key, value in items:
            if key in seen:
                raise CorpusError(f"{path.name}: duplicate key {key!r}")
            seen[key] = value
        return seen

    def constant(value):
        raise CorpusError(f"{path.name}: non-finite number {value}")

    def finite(value):
        number = float(value)
        if not math.isfinite(number):
            raise CorpusError(f"{path.name}: non-finite number {value}")
        return number

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs,
                          parse_constant=constant, parse_float=finite)
    except (OSError, UnicodeDecodeError) as exc:
        raise CorpusError(f"{path.name}: cannot read: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise CorpusError(f"{path.name}: not valid JSON: {exc}") from exc


def load_corpus(corpus: Path, genres: Path | None = None) -> list:
    """Load every scenario, in manifest order. Raises CorpusError listing every
    problem with the file set, the manifest or a scenario's shape. `genres` is
    where a scenario's pack scene is read from (default: this repository's)."""
    if not corpus.is_dir():
        raise CorpusError(f"corpus directory {corpus} does not exist")
    problems = []
    # One format, one schema: a corpus that does not carry its own copy is
    # validated against the core corpus's.
    support = set(SUPPORT_FILES)
    schema_path = corpus / FORMAT_SCHEMA
    if not schema_path.is_file() and corpus.resolve() != DEFAULT_CORPUS.resolve():
        schema_path = DEFAULT_CORPUS / FORMAT_SCHEMA
        support.discard(FORMAT_SCHEMA)
        support.discard(TRACE_SCHEMA)
    schema = load_json(schema_path)
    Draft7Validator.check_schema(schema)
    validator = Draft7Validator(schema)

    manifest = load_json(corpus / "manifest.json")
    if (not isinstance(manifest, dict) or set(manifest) != {"scenarios"}
            or not isinstance(manifest["scenarios"], list)
            or not all(isinstance(i, str) for i in manifest["scenarios"])):
        raise CorpusError('manifest.json: expected {"scenarios": [id, ...]}')
    ids = manifest["scenarios"]
    if not ids:
        raise CorpusError("manifest.json: no scenarios listed")
    if ids != sorted(set(ids)):
        problems.append("manifest.json: scenario ids must be sorted and unique")

    # The directory must hold exactly the manifest's scenarios and the support
    # files: a deleted scenario, an unlisted one, a `.JSON` / `.json5` / `.yaml`
    # twin and a nested directory are all errors, never silently skipped.
    expected = {f"{i}.json" for i in ids} | support
    present = {p.name for p in corpus.iterdir()}
    for name in sorted(expected - present):
        problems.append(f"{name}: listed in manifest.json (or required) but missing")
    for name in sorted(present - expected):
        kind = "directory" if (corpus / name).is_dir() else "file"
        problems.append(f"{name}: unexpected {kind} — not a scenario listed in "
                        f"manifest.json")

    scenarios = []
    for scenario_id in sorted(set(ids)):
        path = corpus / f"{scenario_id}.json"
        if not path.is_file():
            continue
        try:
            scenario = load_json(path)
        except CorpusError as exc:
            problems.append(str(exc))
            continue
        errors = sorted(validator.iter_errors(scenario), key=lambda e: list(e.absolute_path))
        for error in errors:
            where = "/".join(map(str, error.absolute_path)) or "<root>"
            problems.append(f"{path.name}: {where}: {error.message}")
        if errors:
            continue
        if scenario["id"] != scenario_id:
            problems.append(f"{path.name}: id {scenario['id']!r} does not match the "
                            f"file name")
        elif scenario["series"] != scenario_id[0]:
            problems.append(f"{path.name}: series {scenario['series']!r} does not "
                            f"match the id prefix")
        else:
            parts = engine_parts(scenario)
            if parts and scenario["series"] != ENGINE_SERIES:
                problems.append(f"{path.name}: uses {', '.join(parts)}, which only "
                                f"series {ENGINE_SERIES} may: the reference "
                                f"implementation runs every other series")
            elif not parts and scenario["series"] == ENGINE_SERIES:
                problems.append(f"{path.name}: series {ENGINE_SERIES} is for scenarios "
                                f"the reference implementation does not run, and it "
                                f"runs this one")
            else:
                found = [f"{path.name}: {problem}"
                         for problem in engine_problems(scenario, genres)]
                problems.extend(found)
                if not found:
                    scenarios.append(scenario)
    if problems:
        raise CorpusError("\n".join(problems))
    return scenarios


# ------------------------------------------------------------------ engine parts
def engine_parts(scenario: dict) -> list:
    """The parts of a scenario that only a full runtime executes, by name.

    Empty for a scenario the reference implementation runs. A scenario that has
    any is of series E and is checked with `--results`.
    """
    world, pack = scenario.get("world", {}), scenario.get("pack", {})
    parts = []
    if "controllers" in world or "controllers" in pack:
        parts.append("several controllers")
    if any(isinstance(modifier["Magnitude"], dict) and not is_scalable(modifier["Magnitude"])
           for effect in world.get("effects", [])
           for modifier in effect.get("Modifiers", [])):
        parts.append("an AttributeBased magnitude written inline")
    if any(isinstance(effect.get("Duration"), dict) and not is_scalable(effect["Duration"])
           for effect in world.get("effects", [])):
        parts.append("an AttributeBased Duration written inline")
    if any("activate" in step for step in scenario["timeline"]):
        parts.append("ability activation")
    if any(e["check"] == "active" for e in scenario["expect"]):
        parts.append("an `active` check")
    if "scene" in world or "scene" in pack:
        parts.append("a scene")
    if any("move" in step for step in scenario["timeline"]):
        parts.append("a `move` entry")
    if any("evaluate" in step for step in scenario["timeline"]):
        parts.append("a region evaluation")
    return parts


def scene_of(scenario: dict, genres: Path | None = None) -> tuple:
    """`(scene, pack index or None, problems)` of a scenario with a scene. A scene
    a pack names is read from the pack's entity files; one written inline is the
    scenario's own. `scene` is None when there is none or it cannot be read."""
    if "world" in scenario:
        return scenario["world"].get("scene"), None, []
    pack = scenario["pack"]
    if "scene" not in pack:
        return None, None, []
    try:
        index = load_pack(genres or ROOT / "genres", pack["name"])
    except CorpusError as exc:
        return None, None, [str(exc)]
    if isinstance(pack["scene"], dict):
        return pack["scene"], index, []
    scene = index.get("scene", {}).get(pack["scene"])
    if scene is None:
        return None, index, [f"pack {pack['name']!r} has no scene named {pack['scene']!r}"]
    problems = []
    if scene.get("Extends"):
        problems.append(f"scene {pack['scene']!r} extends another scene, which the "
                        f"format does not compose")
    for number, placement in enumerate(scene.get("Placements", []), start=1):
        where = f"scene {pack['scene']!r} placement {number}"
        if placement.get("Enabled", True) is False:
            problems.append(f"{where} is disabled, which the format does not instantiate")
        handle = placement.get("InstanceId")
        if not isinstance(handle, str) or not re.fullmatch(r"[a-z][a-z0-9-]*", handle):
            problems.append(f"{where} has no InstanceId that is a handle "
                            f"([a-z][a-z0-9-]*): got {handle!r}")
    return scene, index, problems


def engine_problems(scenario: dict, genres: Path | None = None) -> list:
    """What the schema cannot say about a scenario with engine parts: that its
    handles and names exist, and the writing rules of a scene. The reference
    implementation finds the same mistakes in the scenarios it runs, by running
    them; nothing here runs these."""
    if not engine_parts(scenario):
        return []
    problems = []
    declared = scenario.get("world", scenario.get("pack")).get("controllers", [])
    controllers = [c["id"] for c in declared]
    # Controllers with an anchor: a `move` names one of them.
    anchored = {c["id"] for c in declared if "position" in c}
    scene, index, found = scene_of(scenario, genres)
    problems += found
    regions = []
    if scene is not None:
        placements = scene.get("Placements", [])
        controllers = [p.get("InstanceId") for p in placements]
        anchored = {p.get("InstanceId") for p in placements if "Position" in p}
        regions = scene.get("Regions", [])
        if index is None:
            world = scenario["world"]
            configurations = [c["name"] for c in world["configurations"]]
            effects = {e["Name"] for e in world.get("effects", [])}
            for duplicate in sorted({c for c in configurations if configurations.count(c) > 1}):
                problems.append(f"duplicate configuration name {duplicate!r}")
            for configuration in world["configurations"]:
                for name in configuration.get("active_effects", []):
                    if name not in effects:
                        problems.append(f"configuration {configuration['name']!r} names "
                                        f"unknown effect {name!r}")
        else:
            configurations = list(index.get("gameplay_controller", {}))
            effects = set(index.get("gameplay_effect", {}))
        for placement in placements:
            where = f"placement {placement.get('InstanceId')!r}"
            if placement.get("Controller") not in configurations:
                problems.append(f"{where} names unknown configuration "
                                f"{placement.get('Controller')!r}")
            for name in placement.get("StartupEffects", []):
                if name not in effects:
                    problems.append(f"{where} names unknown effect {name!r}")
        for region in regions:
            for name in region.get("AppliedEffects", []):
                if name not in effects:
                    problems.append(f"region {region.get('Name')!r} names unknown "
                                    f"effect {name!r}")
        names = [r.get("Name") for r in regions]
        for duplicate in sorted({n for n in names if names.count(n) > 1}):
            problems.append(f"duplicate region name {duplicate!r}")
    scene_checks = [e for e in scenario["expect"] if e["check"] == "scene"]
    if scene_checks and (len(scenario["expect"]) != 1 or scenario["timeline"]
                         or scenario["duration"] != 0):
        problems.append("a `scene` check stands alone: it is the only expectation, "
                        "the timeline is empty and the duration is 0")
    for duplicate in sorted({c for c in controllers if controllers.count(c) > 1}):
        problems.append(f"duplicate controller id {duplicate!r}")

    def known(name, what):
        if name is not None and name not in controllers:
            problems.append(f"{what} names unknown controller {name!r}")

    kinds, previous = {}, 0.0
    for number, step in enumerate(scenario["timeline"], start=1):
        where = f"timeline[{number}]"
        if step["at"] < previous:
            problems.append(f"{where}: timeline is not in time order at t={step['at']}")
        previous = step["at"]
        for key in ("source", "target", "controller", "move"):
            known(step.get(key), f"{where}: {key}")
        if "move" in step and step["move"] in controllers and step["move"] not in anchored:
            problems.append(f"{where}: moves {step['move']!r}, which has no position")
        for key in ("remove_at", "cancel_at"):
            if step.get(key, step["at"]) < step["at"]:
                problems.append(f"{where}: {key} is before the entry's own time")
        if "id" in step:
            if step["id"] in kinds:
                problems.append(f"{where}: duplicate timeline id {step['id']!r}")
            kinds[step["id"]] = next(k for k in ("activate", "apply", "move", "evaluate")
                                     if k in step)
    for number, expectation in enumerate(scenario["expect"], start=1):
        where = f"expect[{number}]"
        known(expectation.get("controller"), f"{where}: controller")
        if expectation.get("at", 0) > scenario["duration"]:
            problems.append(f"{where}: at t={expectation['at']} is past the "
                            f"scenario's duration")
        for key in ("after", "before"):
            if key in expectation and expectation[key] not in kinds:
                problems.append(f"{where}: {key} names unknown timeline id "
                                f"{expectation[key]!r}")
        wanted = {"application": "apply", "activation": "activate"}.get(expectation["check"])
        if wanted and kinds.get(expectation["id"]) != wanted:
            problems.append(f"{where}: id {expectation['id']!r} is not the id of an "
                            f"`{wanted}` entry")
    if regions:
        # The last `move` of an instant is followed by an `evaluate` at that instant:
        # nothing evaluates membership but the harness (README, "Scenes").
        last_move, last_evaluate = {}, {}
        for number, step in enumerate(scenario["timeline"], start=1):
            if "move" in step:
                last_move[step["at"]] = number
            if "evaluate" in step:
                last_evaluate[step["at"]] = number
        for at, number in last_move.items():
            if last_evaluate.get(at, 0) < number:
                problems.append(f"timeline[{number}]: the last `move` at t={at:g} is not "
                                f"followed by an `evaluate` at that instant")
    return problems


# ------------------------------------------------------------------ curves (§9.4.2)
class UnresolvedCurve(Exception):
    """A magnitude names a curve the runtime cannot resolve."""


def is_scalable(magnitude) -> bool:
    return isinstance(magnitude, dict) and magnitude.get("Type") == "ScalableFloat"


def usable_curves(documents) -> dict:
    """`{Name: Points}` of the curves a runtime resolves. A curve whose points are
    not in strictly ascending `In` is refused, and so is every curve of a repeated
    name; a magnitude that names one of those names nothing."""
    documents = list(documents)
    names = [document["Name"] for document in documents]
    return {
        document["Name"]: document["Points"] for document in documents
        if names.count(document["Name"]) == 1
        and all(b["In"] > a["In"] for a, b in zip(document["Points"], document["Points"][1:]))
    }


def curve_value(points: list, x: float) -> float:
    """Linear between two neighbouring points, the first or last `Out` outside them."""
    if x <= points[0]["In"]:
        return float(points[0]["Out"])
    for a, b in zip(points, points[1:]):
        if x <= b["In"]:
            return a["Out"] + (b["Out"] - a["Out"]) * (x - a["In"]) / (b["In"] - a["In"])
    return float(points[-1]["Out"])


def magnitude_at(magnitude, level: int, curves: dict) -> float:
    """A neutral magnitude at a level: the number itself, or `Value × Curve(level)`
    with `Value` 1 when it is absent."""
    if not is_scalable(magnitude):
        return magnitude
    points = curves.get(magnitude["Curve"])
    if points is None:
        raise UnresolvedCurve(magnitude["Curve"])
    return magnitude.get("Value", 1.0) * curve_value(points, level)


# ------------------------------------------------------------- genre-pack adapter
def schema_kind(document) -> str:
    url = document.get("$schema", "") if isinstance(document, dict) else ""
    return url.rsplit("/", 1)[-1].removesuffix(".json")


def load_pack(genres: Path, name: str) -> dict:
    """Every entity of a pack, as {kind: {Name: document}}."""
    entities = genres / name / "entities"
    if not entities.is_dir():
        raise CorpusError(f"genre pack {name!r}: no directory {entities}")
    index: dict = {}
    for path in sorted(entities.glob("*.yaml")):
        for document in yaml.safe_load_all(path.read_text(encoding="utf-8")):
            if not isinstance(document, dict) or "Name" not in document:
                continue
            bucket = index.setdefault(schema_kind(document), {})
            if document["Name"] in bucket:
                raise CorpusError(f"genre pack {name!r}: two "
                                  f"{schema_kind(document)} entities named "
                                  f"{document['Name']!r}")
            bucket[document["Name"]] = document
    return index


# Effect fields the adapter converts, fields that cannot change the attribute or
# tag state of the one controller a scenario models, and everything else — which
# is refused, so a scenario can never quietly drop behaviour.
CONVERTED_EFFECT_FIELDS = frozenset({
    "Name", "DurationPolicy", "Duration", "Period", "Modifiers", "GrantedTags",
    "ApplicationRequiredTags", "ApplicationBlockedTags", "ExecutionPolicy",
    "MaxInstances", "Priority",
})
INERT_EFFECT_FIELDS = frozenset({"$schema", "EffectTags", "GameplayCues", "Metadata"})


def scalar_magnitude(magnitude, what: str):
    """A pack `ScalableFloat` in the corpus's neutral shape: a number when it is a
    static `Value`, the object itself when it reads a `Curve`."""
    if is_scalable(magnitude) and magnitude.get("CurveInput", "Level") == "Level":
        if set(magnitude) <= {"Type", "Value"} and "Value" in magnitude:
            return float(magnitude["Value"])
        if set(magnitude) <= {"Type", "Value", "Curve", "CurveInput"} and "Curve" in magnitude:
            return {k: magnitude[k] for k in ("Type", "Value", "Curve") if k in magnitude}
    raise CorpusError(f"{what}: only a ScalableFloat with a static Value or a Curve "
                      f"can be modelled here, got {magnitude!r}")


def neutral_effect(document: dict, where: str) -> dict:
    """A pack effect in the corpus's neutral shape, magnitudes still unresolved."""
    name = document["Name"]
    unsupported = sorted(set(document) - CONVERTED_EFFECT_FIELDS - INERT_EFFECT_FIELDS)
    if unsupported:
        raise CorpusError(f"{where}: effect {name!r} uses {unsupported}, which a "
                          f"core scenario cannot model (an engine seam or a "
                          f"multi-controller feature)")
    effect = {k: document[k] for k in CONVERTED_EFFECT_FIELDS if k in document}
    if "Duration" in effect:
        effect["Duration"] = scalar_magnitude(effect["Duration"], f"{where}: {name} Duration")
    return effect


def pack_world(scenario: dict, genres: Path) -> dict:
    """Build the neutral world of a `pack` scenario from the pack's entity files."""
    spec = scenario["pack"]
    where = f"{scenario['id']}: pack {spec['name']!r}"
    pack = load_pack(genres, spec["name"])
    controller = pack.get("gameplay_controller", {}).get(spec["controller"])
    if controller is None:
        raise CorpusError(f"{where}: no controller named {spec['controller']!r}")

    # Attributes: every attribute of the sets the controller registers, at the
    # set's DefaultBaseValue unless the controller (then the scenario) overrides.
    attributes: dict = {}
    for registration in controller.get("AttributeSets", []):
        attribute_set = pack.get("attribute_set", {}).get(registration["Name"])
        if attribute_set is None:
            raise CorpusError(f"{where}: no attribute set {registration['Name']!r}")
        for attribute in attribute_set["Attributes"]:
            entry = {"Name": attribute["Name"], "BaseValue": attribute["DefaultBaseValue"]}
            if "Clamping" in attribute:
                entry["Clamping"] = dict(attribute["Clamping"])
            attributes[attribute["Name"]] = entry
        for override in registration.get("Attributes", []):
            if override["Name"] not in attributes:
                raise CorpusError(f"{where}: controller sets unknown attribute "
                                  f"{override['Name']!r}")
            if "BaseValue" in override:
                attributes[override["Name"]]["BaseValue"] = override["BaseValue"]
    for name, value in spec.get("base_values", {}).items():
        if name not in attributes:
            raise CorpusError(f"{where}: base_values names unknown attribute {name!r}")
        attributes[name]["BaseValue"] = value

    scope = spec.get("attributes")
    if scope is not None:
        for name in scope:
            if name not in attributes:
                raise CorpusError(f"{where}: attributes names unknown attribute {name!r}")
        attributes = {name: attributes[name] for name in attributes if name in scope}
        for entry in attributes.values():
            for bound in entry.get("Clamping", {}).values():
                if isinstance(bound, str) and bound not in attributes:
                    raise CorpusError(
                        f"{where}: {entry['Name']} is bounded by {bound!r}, which "
                        f"is outside the scenario's attributes")

    startup, startup_levels = [], []
    if spec.get("startup_effects", True):
        for active in controller.get("ActiveEffects", []):
            # §4.6: a configuration entry needs only its EffectClass, and may give a
            # Level (1 when it does not, §9.9). Every other field is snapshot state,
            # "ignored when a GC is created from a configuration".
            if not isinstance(active, dict) or "EffectClass" not in active:
                raise CorpusError(f"{where}: startup effect entry {active!r} names no "
                                  f"EffectClass")
            startup.append(active["EffectClass"])
            startup_levels.append(active.get("Level", 1))
    used = set(startup) | {step["apply"] for step in scenario["timeline"]}
    used |= {e["cost"] for e in scenario["expect"] if e["check"] == "affordable"}
    effects = []
    for name in sorted(used):
        document = pack.get("gameplay_effect", {}).get(name)
        if document is None:
            raise CorpusError(f"{where}: no effect named {name!r}")
        effects.append(neutral_effect(document, where))

    # Modifiers on attributes outside the scenario's scope are dropped: they
    # cannot reach an in-scope attribute (bounds are closed over the scope above,
    # backing attributes below).
    for effect in effects:
        effect["Modifiers"] = [m for m in effect.get("Modifiers", [])
                               if m["Attribute"] in attributes]
    written = {m["Attribute"] for effect in effects for m in effect["Modifiers"]}
    for effect in effects:
        for modifier in effect["Modifiers"]:
            modifier_where = f"{where}: {effect['Name']} on {modifier['Attribute']}"
            magnitude = modifier["Magnitude"]
            if isinstance(magnitude, dict) and magnitude.get("Type") == "AttributeBased":
                modifier["Magnitude"] = constant_attribute_based(
                    magnitude, attributes, written, modifier_where)
            else:
                modifier["Magnitude"] = scalar_magnitude(magnitude, modifier_where)
    return {
        "attributes": list(attributes.values()),
        "effects": effects,
        "owned_tags": list(controller.get("OwnedTags", [])),
        "startup": startup,
        "startup_levels": startup_levels,
        "curves": usable_curves(pack.get("curve", {}).values()),
    }


def constant_attribute_based(magnitude: dict, attributes: dict, written: set,
                             where: str) -> float:
    """An `AttributeBased` magnitude whose backing attribute cannot change.

    §9.4.2 makes such a magnitude live on a durational modifier and re-evaluated
    on each execution. The reference implementation holds magnitudes constant,
    so the adapter accepts the type only where the two agree: the backing
    attribute is on the same controller (every effect of a scenario is
    self-applied, so `Source` and `Target` name the same GC), no effect of the
    scenario modifies it, and its bounds are static. Its Current Value is then
    its clamped Base Value for the whole run.
    """
    extra = set(magnitude) - {"Type", "BackingAttribute", "Source", "Coefficient",
                              "PreMultiplyAdditive", "PostMultiplyAdditive", "Snapshot"}
    backing = magnitude.get("BackingAttribute")
    if extra or backing not in attributes:
        raise CorpusError(f"{where}: cannot model AttributeBased magnitude "
                          f"{magnitude!r} (backing attribute must be in the "
                          f"scenario's attributes)")
    if backing in written:
        raise CorpusError(f"{where}: backing attribute {backing!r} is modified by "
                          f"an effect of this scenario; a live magnitude is not "
                          f"modelled")
    entry = attributes[backing]
    bounds = entry.get("Clamping", {})
    if any(isinstance(b, str) for b in bounds.values()):
        raise CorpusError(f"{where}: backing attribute {backing!r} has an "
                          f"attribute-referenced bound")
    value = S.apply_bounds(float(entry["BaseValue"]), bounds.get("Min"), bounds.get("Max"))
    return ((value + magnitude.get("PreMultiplyAdditive", 0.0))
            * magnitude.get("Coefficient", 1.0)
            + magnitude.get("PostMultiplyAdditive", 0.0))


# ------------------------------------------------------ neutral world -> simulator
def neutral_world(scenario: dict, genres: Path) -> dict:
    if "pack" in scenario:
        return pack_world(scenario, genres)
    world = scenario["world"]
    return {
        "attributes": world["attributes"],
        "effects": world.get("effects", []),
        "owned_tags": world.get("owned_tags", []),
        "startup": [],
        "startup_levels": [],
        "curves": usable_curves(world.get("curves", [])),
    }


def simulator_effect(effect: dict, apply_at: float, remove_at=None, level: int = 1,
                     curves=None) -> dict:
    """One application of an effect, its magnitudes evaluated at `level`."""
    curves = curves or {}
    try:
        values = [magnitude_at(m["Magnitude"], level, curves)
                  for m in effect.get("Modifiers", [])]
        duration = magnitude_at(effect.get("Duration"), level, curves)
        if duration is not None and not duration > 0:
            # §9.4.2: an evaluated Duration that is not greater than zero fails the
            # application, as an unresolved curve does.
            raise UnresolvedCurve(effect["Name"])
    except UnresolvedCurve:
        failed = {"name": effect["Name"], "duration_policy": "Instant",
                  "apply_at": apply_at, "modifiers": [],
                  "application_required_tags": [UNRESOLVED_CURVE_TAG]}
        if remove_at is not None:
            failed["remove_at"] = remove_at
        return failed
    entry = {
        "name": effect["Name"],
        "duration_policy": effect["DurationPolicy"],
        "apply_at": apply_at,
        "modifiers": [
            {"attribute": m["Attribute"], "operation": m["Operation"],
             "value": value,
             **({"channel": m["Channel"]} if "Channel" in m else {})}
            for m, value in zip(effect.get("Modifiers", []), values)
        ],
    }
    if duration is not None:
        entry["duration"] = duration
    if "Period" in effect:
        entry["period"] = effect["Period"]["Period"]
        entry["execute_on_application"] = effect["Period"].get("ExecuteOnApplication", False)
    for neutral, key in (("ExecutionPolicy", "execution_policy"),
                         ("MaxInstances", "max_instances"),
                         ("GrantedTags", "granted_tags"),
                         ("Priority", "priority"),
                         ("ApplicationRequiredTags", "application_required_tags"),
                         ("ApplicationBlockedTags", "application_blocked_tags")):
        if neutral in effect:
            entry[key] = effect[neutral]
    if remove_at is not None:
        entry["remove_at"] = remove_at
    return entry


def simulator_config(scenario: dict, world: dict) -> tuple:
    """`(config, {timeline id: index of its config entry})`.

    Initialisation comes first, at t = 0 and in this order: the generated effect
    holding the controller's owned tags, then its startup effects in declared
    order. The timeline follows in file order, which is the application order of
    entries that share an instant.
    """
    where = scenario["id"]
    registered = {attribute["Name"] for attribute in world["attributes"]}
    by_name = {}
    for effect in world["effects"]:
        if effect["Name"] in by_name or effect["Name"] == OWNED_TAGS_EFFECT:
            raise CorpusError(f"{where}: duplicate effect name {effect['Name']!r}")
        if "Modifiers" in effect:
            # §9.1: a Modifier whose Attribute the controller does not register is
            # skipped. Its magnitude is never evaluated, so it cannot fail test 3.
            effect = {**effect, "Modifiers": [m for m in effect["Modifiers"]
                                              if m["Attribute"] in registered]}
        by_name[effect["Name"]] = effect

    def lookup(name):
        if name not in by_name:
            raise CorpusError(f"{where}: unknown effect {name!r}")
        return by_name[name]

    entries = []
    if world["owned_tags"]:
        entries.append(simulator_effect(
            {"Name": OWNED_TAGS_EFFECT, "DurationPolicy": "Infinite",
             "GrantedTags": world["owned_tags"]}, 0.0))
    for name, level in zip(world["startup"], world["startup_levels"]):
        entries.append(simulator_effect(lookup(name), 0.0, None, level, world["curves"]))

    indices = {}
    previous = 0.0
    for step in scenario["timeline"]:
        if step["at"] < previous:
            raise CorpusError(f"{where}: timeline is not in time order at "
                              f"t={step['at']}")
        previous = step["at"]
        if "id" in step:
            if step["id"] in indices:
                raise CorpusError(f"{where}: duplicate timeline id {step['id']!r}")
            indices[step["id"]] = len(entries)
        entries.append(simulator_effect(lookup(step["apply"]), step["at"],
                                        step.get("remove_at"), step.get("level", 1),
                                        world["curves"]))

    attributes, clamping = {}, {}
    for attribute in world["attributes"]:
        if attribute["Name"] in attributes:
            raise CorpusError(f"{where}: duplicate attribute {attribute['Name']!r}")
        attributes[attribute["Name"]] = attribute["BaseValue"]
        bounds = attribute.get("Clamping", {})
        if bounds:
            clamping[attribute["Name"]] = {k.lower(): v for k, v in bounds.items()}
    config = {"attributes": attributes, "effects": entries}
    if clamping:
        config["clamping"] = clamping
    return config, indices


# ------------------------------------------------------------------ observations
def all_tag_counts(explicit: dict) -> dict:
    """§7.2 `AllTagCounts`: each held tag counts for itself and every ancestor."""
    counts: dict = {}
    for tag, count in explicit.items():
        parts = tag.split(".")
        for depth in range(1, len(parts) + 1):
            key = ".".join(parts[:depth])
            counts[key] = counts.get(key, 0) + count
    return counts


class Reference:
    """Answers a scenario's expectations from a simulator trace."""

    def __init__(self, scenario: dict, genres: Path) -> None:
        parts = engine_parts(scenario)
        if parts:
            raise CorpusError(f"{scenario['id']}: the reference implementation does "
                              f"not run {', '.join(parts)}; check this scenario "
                              f"against a runtime with --results")
        self.scenario = scenario
        self.world = neutral_world(scenario, genres)
        config, self.indices = simulator_config(scenario, self.world)
        try:
            self.trace = S.run_trace(config, scenario["duration"])
        except S.ConfigError as exc:
            raise CorpusError(f"{scenario['id']}: the reference implementation "
                              f"rejects the scenario: {exc}") from exc
        self.clamping = {a["Name"]: a.get("Clamping", {}) for a in self.world["attributes"]}
        # Config entries that come before the timeline: the generated owned-tags
        # effect, then the startup effects (see `simulator_config`).
        self.offset = (1 if self.world["owned_tags"] else 0) + len(self.world["startup"])

    def trace_document(self) -> dict:
        """The run as a trace (`trace.schema.json`): every event in processing
        order, each with the controller's complete state after it."""
        def state(event) -> dict:
            return {"current": dict(event.attributes), "base": dict(event.base_values),
                    "tags": {t: n for t, n in sorted(event.tags.items()) if n > 0}}

        initial = {"current": dict(self.trace.initial_attributes),
                   "base": dict(self.trace.initial_base_values), "tags": {}}
        events = []
        for event in self.trace.events:
            if event.effect == OWNED_TAGS_EFFECT:
                # A generated effect has no event of its own: the controller's
                # owned tags are part of the state it is created with.
                initial = state(event)
                continue
            entry = {"at": event.time, "event": EVENT_NAMES[event.kind],
                     "effect": event.effect}
            if event.application is not None and event.application >= self.offset:
                entry["timeline"] = event.application - self.offset
            entry["state"] = state(event)
            events.append(entry)
        return {"scenario": self.scenario["id"], "duration": self.scenario["duration"],
                "initial": initial, "events": events}

    def index(self, timeline_id: str) -> int:
        if timeline_id not in self.indices:
            raise CorpusError(f"{self.scenario['id']}: expectation names unknown "
                              f"timeline id {timeline_id!r}")
        return self.indices[timeline_id]

    def snapshot(self, expectation: dict) -> tuple:
        """`(current, base, explicit tag counts)` at the expectation's moment."""
        trace = self.trace
        if "at" in expectation:
            t = expectation["at"]
            if t > self.scenario["duration"]:
                raise CorpusError(f"{self.scenario['id']}: expectation at t={t} is "
                                  f"past the scenario's duration")
            return trace.values_at(t), trace.base_values_at(t), trace.tag_counts_at(t)
        key = "after" if "after" in expectation else "before"
        index = self.index(expectation[key])
        event = trace.after_application(index)
        if event is None:
            raise CorpusError(f"{self.scenario['id']}: timeline entry "
                              f"{expectation[key]!r} is never reached")
        if key == "before":
            first = next(i for i, e in enumerate(trace.events) if e.application == index)
            if first == 0:
                return dict(trace.initial_attributes), dict(trace.initial_base_values), {}
            event = trace.events[first - 1]
        return event.attributes, event.base_values, event.tags

    def observe(self, expectation: dict) -> dict:
        check = expectation["check"]
        if check == "state":
            current, base, tags = self.snapshot(expectation)
            everything = all_tag_counts(tags)
            observed = {}
            for key, source in (("current", current), ("base", base)):
                if key in expectation:
                    for name in expectation[key]:
                        if name not in source:
                            raise CorpusError(f"{self.scenario['id']}: expectation "
                                              f"names unknown attribute {name!r}")
                    observed[key] = {name: source[name] for name in expectation[key]}
            for key, source in (("tags", tags), ("all_tags", everything)):
                if key in expectation:
                    observed[key] = {tag: source.get(tag, 0) for tag in expectation[key]}
            return observed
        if check == "executions":
            return {"count": self.trace.tick_count(expectation["effect"],
                                                   expectation.get("until"))}
        if check == "application":
            index = self.index(expectation["id"])
            first = next((e for e in self.trace.events if e.application == index), None)
            if first is None:
                raise CorpusError(f"{self.scenario['id']}: timeline entry "
                                  f"{expectation['id']!r} is never reached")
            return {"outcome": EVENT_NAMES[first.kind]}
        if check == "events":
            return {"sequence": [
                {"event": EVENT_NAMES[e.kind], "at": e.time}
                for e in self.trace.events if e.effect == expectation["effect"]
            ]}
        if check == "affordable":
            return {"affordable": self.affordable(expectation["cost"], expectation["at"])}
        raise CorpusError(f"{self.scenario['id']}: unknown check {check!r}")

    def affordable(self, cost_name: str, t: float) -> bool:
        """§8.3 cost check: the Cost effect's modifiers applied to each Base Value,
        in authored order and without clamping, leave it at or above the
        attribute's resolved `Min` (0 when it declares none)."""
        cost = next((e for e in self.world["effects"] if e["Name"] == cost_name), None)
        if cost is None:
            raise CorpusError(f"{self.scenario['id']}: unknown cost effect {cost_name!r}")
        if cost["DurationPolicy"] != "Instant":
            raise CorpusError(f"{self.scenario['id']}: cost effect {cost_name!r} is "
                              f"not Instant (§8.3)")
        current, base = self.trace.values_at(t), self.trace.base_values_at(t)
        scratch: dict = {}
        for modifier in cost.get("Modifiers", []):
            value = scratch.get(modifier["Attribute"], base[modifier["Attribute"]])
            magnitude, operation = modifier["Magnitude"], modifier["Operation"]
            if is_scalable(magnitude):
                raise CorpusError(f"{self.scenario['id']}: an `affordable` check gives "
                                  f"no level, so cost effect {cost_name!r} cannot read "
                                  f"a curve")
            if operation in ("Add", "AddPost"):
                value += magnitude
            elif operation == "Multiply":
                value *= 1.0 + magnitude
            else:
                value = magnitude
            scratch[modifier["Attribute"]] = value
        for attribute, value in scratch.items():
            floor = self.clamping[attribute].get("Min", 0.0)
            if isinstance(floor, str):
                floor = current[floor]
            if value < floor:
                return False
        return True


# -------------------------------------------------------------------- comparison
def numbers_equal(actual, expected, rel_tol: float = REL_TOL,
                  abs_tol: float = ABS_TOL) -> bool:
    if isinstance(actual, bool) or not isinstance(actual, (int, float)):
        return False
    return math.isclose(actual, expected, rel_tol=rel_tol, abs_tol=abs_tol)


def compare(expectation: dict, observed, rel_tol: float = REL_TOL,
            abs_tol: float = ABS_TOL) -> list:
    """Differences between one expectation and its observation (empty = pass).

    The tolerances apply to attribute values and event times only; counts,
    outcomes, event names and booleans are always compared exactly.
    """
    if not isinstance(observed, dict):
        return [f"observation must be an object, got {observed!r}"]
    check = expectation["check"]
    problems = []
    if check == "state":
        for key in ("current", "base", "tags", "all_tags"):
            if key not in expectation:
                continue
            got = observed.get(key)
            if not isinstance(got, dict):
                problems.append(f"{key}: missing from the observation")
                continue
            for name, want in expectation[key].items():
                have = got.get(name)
                exact = key in ("tags", "all_tags")
                same = (type(have) is int and have == want) if exact \
                    else numbers_equal(have, want, rel_tol, abs_tol)
                if not same:
                    problems.append(f"{key}.{name}: expected {want!r}, got {have!r}")
    elif check == "executions":
        if type(observed.get("count")) is not int or observed["count"] != expectation["count"]:
            problems.append(f"count: expected {expectation['count']!r}, got "
                            f"{observed.get('count')!r}")
    elif check == "application":
        if observed.get("outcome") != expectation["outcome"]:
            problems.append(f"outcome: expected {expectation['outcome']!r}, got "
                            f"{observed.get('outcome')!r}")
    elif check == "events":
        want, got = expectation["sequence"], observed.get("sequence")
        same = isinstance(got, list) and len(got) == len(want) and all(
            isinstance(g, dict) and g.get("event") == w["event"]
            and numbers_equal(g.get("at"), w["at"], rel_tol, abs_tol)
            for g, w in zip(got, want))
        if not same:
            problems.append(f"sequence: expected {want!r}, got {got!r}")
    elif check == "affordable":
        if observed.get("affordable") is not expectation["affordable"]:
            problems.append(f"affordable: expected {expectation['affordable']!r}, got "
                            f"{observed.get('affordable')!r}")
    elif check == "activation":
        if observed.get("outcome") != expectation["outcome"]:
            problems.append(f"outcome: expected {expectation['outcome']!r}, got "
                            f"{observed.get('outcome')!r}")
    elif check == "active":
        if observed.get("active") is not expectation["active"]:
            problems.append(f"active: expected {expectation['active']!r}, got "
                            f"{observed.get('active')!r}")
    elif check == "scene":
        if observed.get("loaded") is not expectation["loaded"]:
            problems.append(f"loaded: expected {expectation['loaded']!r}, got "
                            f"{observed.get('loaded')!r}")
    return problems


# --------------------------------------------------------------------- traces
def trace_validator() -> Draft7Validator:
    schema = load_json(DEFAULT_CORPUS / TRACE_SCHEMA)
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def state_problems(expected: dict, observed: dict, rel_tol: float, abs_tol: float) -> list:
    problems = []
    for key in ("current", "base"):
        want, got = expected[key], observed[key]
        if set(want) != set(got):
            problems.append(f"{key} holds {sorted(got)}, expected {sorted(want)}")
            continue
        for name in sorted(want):
            if not numbers_equal(got[name], want[name], rel_tol, abs_tol):
                problems.append(f"{key} {name} is {got[name]!r}, expected {want[name]!r}")
    if expected["tags"] != observed["tags"]:
        problems.append(f"tags are {observed['tags']!r}, expected {expected['tags']!r}")
    return problems


def compare_traces(expected: dict, observed: dict, rel_tol: float = REL_TOL,
                   abs_tol: float = ABS_TOL) -> list:
    """Problems that make `observed` a different run from `expected`. Both are
    single-controller traces that already validate against the schema."""
    problems = []
    if observed["scenario"] != expected["scenario"]:
        problems.append(f"scenario is {observed['scenario']!r}")
    if not numbers_equal(observed["duration"], expected["duration"], rel_tol, abs_tol):
        problems.append(f"duration is {observed['duration']!r}, expected "
                        f"{expected['duration']!r}")
    if "initial" not in observed:
        return problems + ["the trace names controllers, the scenario has one"]
    problems += [f"initial: {p}" for p in
                 state_problems(expected["initial"], observed["initial"], rel_tol, abs_tol)]
    want, got = expected["events"], observed["events"]
    if len(want) != len(got):
        problems.append(f"{len(got)} event(s), expected {len(want)}")
    for number, (e, o) in enumerate(zip(want, got)):
        label = f"events[{number}] ({e['event']} {e['effect']} at {e['at']:g})"
        if (o["event"], o.get("effect"), o.get("ability")) != (e["event"], e["effect"], None):
            name = o.get("effect", o.get("ability"))
            problems.append(f"{label}: is {o['event']} {name}")
            # Everything after an event out of place differs too: report the first.
            break
        if not numbers_equal(o["at"], e["at"], rel_tol, abs_tol):
            problems.append(f"{label}: at {o['at']!r}")
        if o.get("timeline") != e.get("timeline"):
            problems.append(f"{label}: timeline is {o.get('timeline')!r}, expected "
                            f"{e.get('timeline')!r}")
        problems += [f"{label}: {p}" for p in
                     state_problems(e["state"], o["state"], rel_tol, abs_tol)]
    return problems


def reference_traces(corpus: Path = DEFAULT_CORPUS, genres: Path | None = None) -> dict:
    """`{scenario id: trace}` for every scenario the reference implementation runs.
    A scenario with engine parts has no reference trace."""
    genres = genres or corpus.parent.parent / "genres"
    return {s["id"]: Reference(s, genres).trace_document()
            for s in load_corpus(corpus, genres) if not engine_parts(s)}


def write_traces(out: Path, corpus: Path = DEFAULT_CORPUS, genres: Path | None = None) -> int:
    out.mkdir(parents=True, exist_ok=True)
    traces = reference_traces(corpus, genres)
    for scenario_id, trace in traces.items():
        (out / f"{scenario_id}.trace.json").write_text(
            json.dumps(trace, indent=2) + "\n", encoding="utf-8")
    return len(traces)


def check_traces(directory: Path, corpus: Path = DEFAULT_CORPUS, genres: Path | None = None,
                 rel_tol: float = REL_TOL, abs_tol: float = ABS_TOL) -> dict:
    """Compare a runtime's traces with the reference's. Returns
    `{"traces": compared, "validated": schema-only, "failures": [...]}`.

    Every scenario the reference runs needs `<id>.trace.json` in `directory`. A
    scenario with engine parts has no reference trace: its file, when present, is
    validated against the schema and not compared."""
    genres = genres or corpus.parent.parent / "genres"
    validator = trace_validator()
    scenarios = load_corpus(corpus, genres)
    known = {s["id"] for s in scenarios}
    failures, compared, validated = [], 0, 0
    for path in sorted(directory.iterdir()):
        if not path.name.endswith(".trace.json") or path.name[:-11] not in known:
            failures.append(f"{path.name}: not the trace of a scenario of this corpus")
    for scenario in scenarios:
        sid = scenario["id"]
        path = directory / f"{sid}.trace.json"
        engine = bool(engine_parts(scenario))
        if not path.is_file():
            if not engine:
                failures.append(f"{sid}: no trace ({path.name})")
            continue
        try:
            observed = load_json(path)
        except CorpusError as exc:
            failures.append(str(exc))
            continue
        errors = sorted(validator.iter_errors(observed), key=lambda e: list(e.path))
        if errors:
            first = errors[0]
            location = "/".join(str(p) for p in first.path) or "(root)"
            failures.append(f"{sid}: trace does not match trace.schema.json at "
                            f"{location}: {first.message}")
            continue
        if engine:
            validated += 1
            continue
        compared += 1
        try:
            expected = Reference(scenario, genres).trace_document()
        except CorpusError as exc:
            failures.append(str(exc))
            continue
        failures += [f"{sid}: trace: {p}" for p in
                     compare_traces(expected, observed, rel_tol, abs_tol)]
    return {"traces": compared, "validated": validated, "failures": failures}


def where_of(expectation: dict) -> str:
    for key in ("at", "after", "before", "until", "id"):
        if key in expectation:
            return f"{expectation['check']} {key}={expectation[key]!r}"
    return expectation["check"]


def run(corpus: Path = DEFAULT_CORPUS, genres: Path | None = None, results=None,
        rel_tol: float = REL_TOL, abs_tol: float = ABS_TOL) -> dict:
    """Run the corpus. Returns `{"scenarios": n, "checks": n, "failures": [...]}`.

    `rel_tol` and `abs_tol` loosen the number comparison for `results` produced by
    a single-precision runtime. The reference implementation is always compared at
    the corpus's own tolerance, so they are refused without `results`.

    Raises CorpusError when the corpus cannot be loaded at all.
    """
    if results is None and (rel_tol, abs_tol) != (REL_TOL, ABS_TOL):
        raise ValueError("a tolerance applies to `results` only: the reference "
                         "implementation is held to the corpus's own")
    genres = genres or corpus.parent.parent / "genres"
    scenarios = load_corpus(corpus, genres)
    failures, checks = [], 0
    if results is not None:
        unknown = sorted(set(results) - {s["id"] for s in scenarios})
        if unknown:
            failures.append(f"results name unknown scenario(s) {unknown}")
    for scenario in scenarios:
        sid = scenario["id"]
        try:
            # The reference is always built, so a scenario the adapter cannot
            # express (an unknown effect, an unmodellable pack field) fails here
            # whichever implementation is being checked. The one exception is a
            # scenario with engine parts: the reference refuses it by name, and
            # only another runtime's observations can be compared.
            reference = None
            if results is None or not engine_parts(scenario):
                reference = Reference(scenario, genres)
            if results is None:
                observations = [reference.observe(e) for e in scenario["expect"]]
            else:
                observations = results.get(sid)
                if not isinstance(observations, list) or \
                        len(observations) != len(scenario["expect"]):
                    failures.append(f"{sid}: results must hold one observation per "
                                    f"expectation ({len(scenario['expect'])})")
                    continue
        except CorpusError as exc:
            failures.append(str(exc))
            continue
        for number, (expectation, observed) in enumerate(
                zip(scenario["expect"], observations), start=1):
            checks += 1
            for problem in compare(expectation, observed, rel_tol, abs_tol):
                failures.append(f"{sid}: expect[{number}] ({where_of(expectation)}): "
                                f"{problem}")
    return {"scenarios": len(scenarios), "checks": checks, "failures": failures}


def tolerance(text: str) -> float:
    """An argparse type: a finite tolerance no tighter than the corpus's own."""
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number") from None
    if not math.isfinite(value) or value < REL_TOL:
        raise argparse.ArgumentTypeError(
            f"{text!r} must be a finite number of at least {REL_TOL:g}, the corpus's "
            "own tolerance")
    return value


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS,
                        help="corpus directory (default: conformance/core)")
    parser.add_argument("--genres", type=Path,
                        help="genre packs directory (default: genres/ beside conformance/)")
    parser.add_argument("--results", type=Path,
                        help="observations from another runtime, instead of running "
                             "the reference implementation")
    parser.add_argument("--trace", type=Path, metavar="DIR",
                        help="also write the reference implementation's trace of "
                             "every scenario it runs to DIR/<id>.trace.json")
    parser.add_argument("--traces", type=Path, metavar="DIR",
                        help="compare another runtime's traces (DIR/<id>.trace.json) "
                             "with the reference implementation's, instead of "
                             "checking expectations")
    parser.add_argument("--rel-tol", type=tolerance, default=REL_TOL, metavar="TOL",
                        help="relative tolerance for attribute values and event times "
                             f"in --results (default and minimum: {REL_TOL:g})")
    parser.add_argument("--abs-tol", type=tolerance, default=ABS_TOL, metavar="TOL",
                        help="absolute tolerance for attribute values and event times "
                             f"in --results (default and minimum: {ABS_TOL:g})")
    args = parser.parse_args(argv)
    loosened = (args.rel_tol, args.abs_tol) != (REL_TOL, ABS_TOL)
    if loosened and not (args.results or args.traces):
        parser.error("--rel-tol and --abs-tol apply to --results and --traces only: "
                     "the reference implementation is held to the corpus's own tolerance")
    if args.traces and (args.results or args.trace):
        parser.error("--traces is a mode of its own: it cannot be combined with "
                     "--results or --trace")
    if args.traces:
        try:
            if not args.traces.is_dir():
                raise CorpusError(f"trace directory {args.traces} does not exist")
            outcome = check_traces(args.traces, args.corpus, args.genres,
                                   args.rel_tol, args.abs_tol)
        except CorpusError as exc:
            for line in str(exc).splitlines():
                print(f"FAIL {line}")
            print("core conformance: FAILED — the corpus could not be loaded")
            return 1
        for failure in outcome["failures"]:
            print(f"FAIL {failure}")
        mode = "traces"
        if loosened:
            mode += f", rel-tol {args.rel_tol:g}, abs-tol {args.abs_tol:g}"
        status = "FAILED" if outcome["failures"] else "ok"
        print(f"core conformance ({mode}): {status} — {outcome['traces']} trace(s) "
              f"compared, {outcome['validated']} validated only, "
              f"{len(outcome['failures'])} failure(s)")
        return 1 if outcome["failures"] else 0
    try:
        results = load_json(args.results) if args.results else None
        if results is not None and not isinstance(results, dict):
            raise CorpusError(f"{args.results.name}: expected an object keyed by scenario id")
        outcome = run(args.corpus, args.genres, results, args.rel_tol, args.abs_tol)
        if args.trace:
            written = write_traces(args.trace, args.corpus, args.genres)
            print(f"wrote {written} reference trace(s) to {args.trace}")
    except CorpusError as exc:
        for line in str(exc).splitlines():
            print(f"FAIL {line}")
        print("core conformance: FAILED — the corpus could not be loaded")
        return 1
    for failure in outcome["failures"]:
        print(f"FAIL {failure}")
    series = {}
    for scenario_id in load_json(args.corpus / "manifest.json")["scenarios"]:
        series[scenario_id[0]] = series.get(scenario_id[0], 0) + 1
    breakdown = " ".join(f"{s}:{series[s]}" for s in SERIES + ENGINE_SERIES if s in series)
    mode = "results" if args.results else "reference"
    if loosened:
        # A result obtained at a looser tolerance says so, on the line a reader quotes.
        mode += f", rel-tol {args.rel_tol:g}, abs-tol {args.abs_tol:g}"
    status = "FAILED" if outcome["failures"] else "ok"
    print(f"core conformance ({mode}): {status} — {outcome['scenarios']} scenarios "
          f"({breakdown}), {outcome['checks']} checks, "
          f"{len(outcome['failures'])} failure(s)")
    return 1 if outcome["failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
