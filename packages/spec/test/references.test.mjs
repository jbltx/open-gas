// The cases of scripts/test_check_example_references.py, against the JS port directly.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { checkReferences } from '../build/dist/references.js';

const BASE = 'https://ugas.jbltx.com/0/schemas/';
const e = (type, fields) => ({ $schema: `${BASE}${type}.json`, ...fields });
const ATTRIBUTE = e('attribute_set', { Name: 'Vitals', Attributes: [{ Name: 'Health', DefaultBaseValue: 100 }] });
const REGISTRY = e('gameplay_tag', { Tags: [{ Tag: 'Faction.Enemy' }] });

const run = (...entities) =>
  checkReferences(entities.map((entity, i) => ({ path: `e${i}.yaml`, entity })), { scope: 'fixture' });

function expectIssues(issues, ...needles) {
  const lines = issues.map((i) => `${i.path}: ${i.message}`);
  if (!needles.length) return assert.deepEqual(lines, []);
  for (const n of needles) assert.ok(lines.some((l) => l.includes(n)), `missing ${n} in ${JSON.stringify(lines)}`);
}

test('scene references are checked', () => {
  expectIssues(
    run(ATTRIBUTE, REGISTRY, e('scene', {
      Name: 'Arena',
      Placements: [{ Controller: 'Goblin', StartupTags: ['Faction.Player'], StartupEffects: [{ EffectClass: 'Missing_GE' }], AttributeOverrides: { Mana: 10 } }],
      Regions: [{
        Name: 'Pit', Shape: 'Sphere', Origin: [0, 0, 0], Radius: 4,
        Filter: { ExcludeTags: ['State.Immune'] }, GrantedTags: ['Zone.Hazard.Fire'],
      }],
      SpawnPoints: [{ Name: 'Respawn', Tags: ['Spawn.Player'] }],
    })),
    "'Faction.Player'", "'Missing_GE'", "'Mana'", "'Zone.Hazard.Fire'", "'State.Immune'", "'Spawn.Player'",
  );
});

test('effect magnitudes and area tags are checked', () => {
  expectIssues(
    run(ATTRIBUTE, REGISTRY, e('gameplay_effect', {
      Name: 'GE_Blast',
      DurationPolicy: 'Instant',
      Modifiers: [{ Attribute: 'Health', Operation: 'Add', Magnitude: { Type: 'AttributeBased', BackingAttribute: 'AttackPower' } }],
      Area: { Shape: 'Sphere', Radius: { Type: 'SetByCaller', DataTag: 'Data.Radius' }, RequireTags: ['Faction.Enemy'], ExcludeTags: ['State.Dead'] },
    })),
    "'AttackPower'", "'Data.Radius'", "'State.Dead'",
  );
});

test("a magnitude's Curve names a curve", () => {
  const curve = e('curve', { Name: 'DamageByLevel', Points: [{ In: 1, Out: 10 }, { In: 5, Out: 50 }] });
  expectIssues(
    run(ATTRIBUTE, curve, e('gameplay_effect', {
      Name: 'GE_Blast',
      DurationPolicy: 'HasDuration',
      Duration: { Type: 'ScalableFloat', Curve: 'MissingDurationCurve' },
      Modifiers: [
        { Attribute: 'Health', Operation: 'Add', Magnitude: { Type: 'ScalableFloat', Curve: 'DamageByLevel' } },
        { Attribute: 'Health', Operation: 'Add', Magnitude: { Type: 'ScalableFloat', Value: 2, Curve: 'MissingCurve' } },
      ],
    })),
    "Duration.Curve 'MissingDurationCurve' names no curve",
    "Modifiers.Magnitude.Curve 'MissingCurve' names no curve",
  );
  expectIssues(run(ATTRIBUTE, curve, e('gameplay_effect', {
    Name: 'GE_Blast', DurationPolicy: 'Instant',
    Modifiers: [{ Attribute: 'Health', Operation: 'Add', Magnitude: { Type: 'ScalableFloat', Curve: 'DamageByLevel' } }],
  })));
});

test('curve points are in strictly ascending In and curve names are unique', () => {
  expectIssues(
    run(
      e('curve', { Name: 'Falling', Points: [{ In: 5, Out: 1 }, { In: 1, Out: 2 }] }),
      e('curve', { Name: 'Repeated', Points: [{ In: 1, Out: 1 }, { In: 1, Out: 2 }] }),
      e('curve', { Name: 'Repeated', Points: [{ In: 1, Out: 1 }, { In: 2, Out: 2 }] }),
    ),
    "curve 'Falling' has Points that are not in strictly ascending In",
    "curve 'Repeated' has Points that are not in strictly ascending In",
    "curve 'Repeated' is already defined in",
  );
});

test('no registry is fine when no tag is used', () => {
  expectIssues(run(ATTRIBUTE, e('gameplay_effect', {
    Name: 'GE_Hit', DurationPolicy: 'Instant',
    Modifiers: [{ Attribute: 'Health', Operation: 'Add', Magnitude: { Type: 'ScalableFloat', Value: -1 } }],
  })));
});

test('no registry fails once a tag is used', () => {
  const issues = run(ATTRIBUTE, e('gameplay_effect', { Name: 'GE_Hit', DurationPolicy: 'Instant', GrantedTags: ['State.Damaged'] }));
  expectIssues(issues, 'no tag registry');
  assert.equal(issues.at(-1).path, 'fixture/');
});

test('task Params.InputID is checked', () => {
  expectIssues(
    run(REGISTRY, e('input_action', { Name: 'Jump', ValueType: 'Digital' }),
      e('gameplay_ability', { Name: 'GA_Charge', Tasks: [{ Type: 'WaitInputRelease', Params: { InputID: 'Charge' } }] })),
    "Tasks.Params.InputID 'Charge'",
  );
});

test("mapping bindings must be in the mapping's action set", () => {
  expectIssues(
    run(
      e('input_action', { Name: 'Jump', ValueType: 'Digital' }),
      e('input_action', { Name: 'Steer', ValueType: 'Axis1D' }),
      e('input_action_set', { Name: 'OnFoot', Actions: ['Jump'] }),
      e('input_action_set', { Name: 'InVehicle', Actions: ['Steer'] }),
      e('input_mapping', {
        ActionSet: 'OnFoot',
        Bindings: [
          { Action: 'Jump', Inputs: [{ Device: 'Keyboard', Input: 'Space' }] },
          { Action: 'Steer', Inputs: [{ Device: 'Keyboard', Input: 'A' }] },
        ],
      }),
    ),
    "'Steer' is not in action set 'OnFoot'",
  );
});

const SETS = [
  e('input_action_set', { Name: 'OnFoot', Actions: [] }),
  e('input_action_set', { Name: 'InVehicle', Actions: [] }),
];
const MAP = (ActionSet, Platform) =>
  e('input_mapping', { ActionSet, ...(Platform ? { Platform } : {}), Bindings: [] });

test('a pair of action set and platform has at most one mapping (§11.5)', () => {
  expectIssues(
    run(...SETS, MAP('OnFoot', 'PC'), MAP('OnFoot', 'PC')),
    "e2.yaml: input mapping for action set 'OnFoot' and platform 'PC' is repeated (§11.5)",
    "e3.yaml: input mapping for action set 'OnFoot' and platform 'PC' is repeated (§11.5)",
  );
});

test('a mapping with no platform is repeated like any other (§11.5)', () => {
  expectIssues(
    run(...SETS, MAP('OnFoot'), MAP('OnFoot')),
    "e2.yaml: input mapping for action set 'OnFoot' and no platform is repeated (§11.5)",
    "e3.yaml: input mapping for action set 'OnFoot' and no platform is repeated (§11.5)",
  );
});

test('a platform mapping and a platformless one for the same set are distinct pairs', () => {
  expectIssues(run(...SETS, MAP('OnFoot', 'PC'), MAP('OnFoot')));
});

test('the same platform for two action sets is two pairs', () => {
  expectIssues(run(...SETS, MAP('OnFoot', 'PC'), MAP('InVehicle', 'PC')));
});

const key = (k) => ({ Device: 'Keyboard', Input: `Keyboard.${k}` });
const MOVE = (ValueType) => [
  e('input_action', { Name: 'Move', ValueType }),
  e('input_action_set', { Name: 'OnFoot', Actions: ['Move'] }),
  e('input_mapping', {
    ActionSet: 'OnFoot',
    Bindings: [{ Action: 'Move', CompositeInputs: { Up: key('W'), Forward: key('E'), Backward: key('Q') } }],
  }),
];

test('Forward and Backward on an Axis2D composite are reported (§11.5)', () => {
  expectIssues(
    run(...MOVE('Axis2D')),
    "e2.yaml: Bindings.CompositeInputs.Forward is set for Axis2D action 'Move' (§11.5)",
    "e2.yaml: Bindings.CompositeInputs.Backward is set for Axis2D action 'Move' (§11.5)",
  );
});

test('Forward and Backward on an Axis3D composite are fine', () => {
  expectIssues(run(...MOVE('Axis3D')));
});

test('a vector input on a Digital or Axis1D binding is reported (§11.5)', () => {
  const input = (Device, Input) => [{ Device, Input }];
  expectIssues(
    run(
      e('input_action', { Name: 'Fire', ValueType: 'Digital' }),
      e('input_action', { Name: 'Steer', ValueType: 'Axis1D' }),
      e('input_action', { Name: 'Move', ValueType: 'Axis2D' }),
      e('input_action_set', { Name: 'OnFoot', Actions: ['Fire', 'Steer', 'Move'] }),
      e('input_mapping', {
        ActionSet: 'OnFoot',
        Bindings: [
          { Action: 'Fire', Inputs: input('Mouse', 'Mouse.Axis') },
          { Action: 'Steer', Inputs: input('Gamepad', 'Gamepad.LeftStick') },
          { Action: 'Steer', Inputs: input('Gamepad', 'Gamepad.LeftStick.X') },
          { Action: 'Move', Inputs: input('Gamepad', 'Gamepad.RightStick') },
        ],
      }),
    ),
    "e4.yaml: Bindings.Inputs names vector input 'Mouse.Axis' for Digital action 'Fire' (§11.5)",
    "e4.yaml: Bindings.Inputs names vector input 'Gamepad.LeftStick' for Axis1D action 'Steer' (§11.5)",
  );
});

test("an input modifier's CurvePoints share no In (§11.6)", () => {
  const curve = (Name, CurvePoints) =>
    e('input_modifier', { Name, Type: 'ResponseCurve', Params: { CurveType: 'Custom', CurvePoints } });
  expectIssues(
    run(
      curve('Twice', [{ In: 0.5, Out: 0.2 }, { In: 0, Out: 0 }, { In: 0.5, Out: 0.8 }]),
      curve('Unordered', [{ In: 1, Out: 1 }, { In: 0, Out: 0 }]),
    ),
    "e0.yaml: input modifier 'Twice' has CurvePoints with a repeated In (§11.6)",
  );
  expectIssues(run(curve('Unordered', [{ In: 1, Out: 1 }, { In: 0, Out: 0 }])));
});

test('a parent of a registered tag counts as registered', () => {
  expectIssues(run(REGISTRY, e('gameplay_effect', { Name: 'GE', DurationPolicy: 'Instant', GrantedTags: ['Faction'] })));
});

test('without a scope, messages carry no directory', () => {
  const [issue] = checkReferences([{ path: 'a.json', entity: e('gameplay_ability', { Name: 'GA', Cost: 'Nope' }) }]);
  assert.deepEqual(issue, { path: 'a.json', message: "Cost 'Nope' names no effect" });
});

test('an attribute written as a document of its own is not an entity (§6.2)', () => {
  expectIssues(
    run(e('attribute', { Name: 'Mana', DefaultBaseValue: 100 })),
    "$schema 'attribute' is not a UGAS entity schema",
  );
});

test('a save document is a known kind, and no reference rule reads it yet (§14)', () => {
  expectIssues(
    run(
      e('gc_snapshot', {
        Version: 1,
        OwnerActorID: 'hero',
        AttributeSets: [],
        ActiveEffects: [{ Handle: '1', EffectClass: 'GE_Nope', DurationPolicy: 'Infinite', Level: 1 }],
        GrantedAbilities: [],
      }),
      e('world_save', { Version: 1, Scene: 'Nowhere', Time: 0, Instances: [] }),
    ),
  );
});

test("an override must name an attribute the placement's controller registers", () => {
  const crate = e('gameplay_controller', { Name: 'Crate', OwnerActor: { ActorType: 'Prop' }, AttributeSets: [{ Name: 'Combat' }] });
  const combat = e('attribute_set', { Name: 'Combat', Attributes: [{ Name: 'Armor', DefaultBaseValue: 0 }] });
  const scene = (overrides) => e('scene', { Name: 'Yard', Placements: [{ Controller: 'Crate', AttributeOverrides: overrides }] });
  expectIssues(
    run(ATTRIBUTE, combat, crate, scene({ Armor: 5, Health: 60 })),
    "Placements.AttributeOverrides 'Health' is not registered by controller 'Crate'",
  );
  expectIssues(run(ATTRIBUTE, combat, crate, scene({ Armor: 5 })));
});
