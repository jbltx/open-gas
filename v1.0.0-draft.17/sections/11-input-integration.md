## 11. Input Integration

### 11.1 Command Pattern Overview

The UGAS input system implements the Command pattern to decouple hardware inputs from ability execution. This separation enables:

- Controller remapping without code changes

- Platform-specific input schemes

- Input buffering and queuing

- Context-driven input switching via Gameplay Tags

The input layer defines four formal entity schemas that sit between raw hardware and the ability system:

``` mermaid
flowchart TB
    accTitle: Input integration pipeline
    accDescr: Device input passes through a modifier pipeline to an action identified by InputID, then through an action set context to ability activation.
    Device[Device Input] --> Modifiers[Modifier Pipeline]
    Modifiers --> Action["Action (InputID)"]
    Action --> ActionSet["Action Set (context)"]
    ActionSet --> Ability[Ability Activation]
```

The *Mapping* entity connects Device Inputs to Actions, applying Modifiers along the way. Action Sets group Actions into switchable contexts driven by Gameplay Tags on the owning GC.

### 11.2 Input Actions

An Input Action is a named, semantic input intent — the logical "what", not the physical "how". Actions decouple gameplay logic from hardware: an ability binds to the Action `Fire`, never to `Mouse.LeftButton`.

Each Action declares a value type and a trigger behavior:

| Value Type | Description |
|----|----|
| Digital | Boolean on/off. Emits Started/Ongoing/Completed trigger events. |
| Axis1D | Single float axis (e.g. throttle, steering). Emits a continuous value each frame while nonzero. |
| Axis2D | Two-component vector (e.g. movement direction, camera look). |
| Axis3D | Three-component vector (e.g. VR hand position, gyroscope orientation). |

| Trigger Behavior | Description |
|----|----|
| OnPressed | Fire once when input goes from zero to nonzero (default). |
| OnReleased | Fire once when input returns to zero. |
| WhileHeld | Fire every frame while input is nonzero. |
| OnTap | Fire once on press-then-release within `TapThreshold` seconds. |
| OnDoubleTap | Fire on two taps within `DoubleTapWindow` seconds. |

``` yaml
Name: Fire
ValueType: Digital
TriggerBehavior: OnPressed
ConsumeInput: true
Tags:
  ActionTags:
    - Input.Type.Combat
Metadata:
  DisplayName: Fire Weapon
  Category: Combat
```

The `Name` field is the value that `InputID` fields on `GrantedAbilities` (§4) and `WaitInputRelease` tasks (§10.3) resolve to. Implementations MUST use exact string matching between `Action.Name` and `InputID`.

`ConsumeInput` controls whether this action consumes the underlying input event. When `true` (the default), lower-priority actions bound to the same hardware input do not receive the event. When `false`, the event propagates.

`Tags.ActionTags` enable bulk operations. A Gameplay Effect that grants the tag `Input.Blocked.Combat` could suppress all actions tagged `Input.Type.Combat` without listing them individually.

### 11.3 Action Sets

An Action Set is a context-based group of Actions that are active together. When a player enters a vehicle, the `OnFoot` set deactivates and the `InVehicle` set activates — driven by the same tag-based activation rules that govern abilities.

``` yaml
Name: OnFoot
Actions:
  - Move
  - Look
  - Fire
  - Aim
  - Reload
  - Jump
  - Sprint
Priority: 0
ActivationTags:
  RequiredTags:
    - State.Alive
  BlockedTags:
    - State.InVehicle
    - State.Cutscene
InputBuffer:
  Enabled: true
  BufferWindow: 0.12
  MaxBufferSize: 2
```

#### Activation Rules

Action Sets activate and deactivate based on the owning GC’s tag state, evaluated whenever owned tags change:

1.  ALL tags in `ActivationTags.RequiredTags` MUST be present on the GC (AND logic).

2.  NONE of the tags in `ActivationTags.BlockedTags` MAY be present (OR logic to block).

3.  Multiple Action Sets MAY be active simultaneously. When two active sets contain the same Action, the set with the highest `Priority` wins for that Action.

4.  When `Exclusive` is `true`, activating this set deactivates all other non-exclusive sets at the same or lower priority. This is appropriate for modal contexts (vehicle controls, cutscenes, menu navigation).

The runtime SHOULD store the list of currently active Action Set names on the GC’s `ActiveActionSets` field for debugging and serialization.

#### Per-Set Input Buffering

Each Action Set MAY override the global input buffer configuration (see §11.7). This enables per-context tuning:

- Fighting games: aggressive buffering (0.1s window, 5 buffer size)

- Platformers: moderate buffering (0.15s window, 3 buffer size)

- Menus: no buffering (avoid accidental double-confirms)

- Driving: no buffering (analog inputs are continuous, not event-based)

### 11.4 Device Inputs

A Device Input is a canonical, engine-agnostic identifier for a physical input on a hardware device. Device Inputs are referenced inline within Mappings using a `Device` + `Input` pair — they are not standalone entity files, since hardware is a finite catalogue, not game-specific authored data.

Identifiers use hierarchical dot notation, `{Category}.{Identifier}`. For the `Keyboard`, `Mouse`, `Gamepad` and `Gyro` devices the catalogue below is closed: a Mapping that names any other identifier for one of these devices is invalid, so that a Mapping written for one implementation binds the same inputs in every other. The schema (`schemas/input_mapping.json`) carries the same lists.

<table style="width:100%;">
<colgroup>
<col style="width: 16%" />
<col style="width: 16%" />
<col style="width: 66%" />
</colgroup>
<thead>
<tr>
<th style="text-align: left;">Device</th>
<th style="text-align: left;">Reports</th>
<th style="text-align: left;">Inputs</th>
</tr>
</thead>
<tbody>
<tr>
<td style="text-align: left;"><p>Keyboard</p></td>
<td style="text-align: left;"><p>Button</p></td>
<td style="text-align: left;"><p><code>Key.A</code> to <code>Key.Z</code>, <code>Key.0</code> to <code>Key.9</code>, <code>Key.F1</code> to <code>Key.F12</code></p>
<p><code>Key.Space</code>, <code>Key.Enter</code>, <code>Key.Escape</code>, <code>Key.Tab</code>, <code>Key.Backspace</code>, <code>Key.Delete</code>, <code>Key.Insert</code>, <code>Key.Home</code>, <code>Key.End</code>, <code>Key.PageUp</code>, <code>Key.PageDown</code>, <code>Key.CapsLock</code></p>
<p><code>Key.LeftShift</code>, <code>Key.RightShift</code>, <code>Key.LeftCtrl</code>, <code>Key.RightCtrl</code>, <code>Key.LeftAlt</code>, <code>Key.RightAlt</code>, <code>Key.LeftMeta</code>, <code>Key.RightMeta</code></p>
<p><code>Key.UpArrow</code>, <code>Key.DownArrow</code>, <code>Key.LeftArrow</code>, <code>Key.RightArrow</code></p>
<p><code>Key.Minus</code>, <code>Key.Equals</code>, <code>Key.LeftBracket</code>, <code>Key.RightBracket</code>, <code>Key.Backslash</code>, <code>Key.Semicolon</code>, <code>Key.Quote</code>, <code>Key.Comma</code>, <code>Key.Period</code>, <code>Key.Slash</code>, <code>Key.Backquote</code></p>
<p><code>Key.Numpad0</code> to <code>Key.Numpad9</code>, <code>Key.NumpadAdd</code>, <code>Key.NumpadSubtract</code>, <code>Key.NumpadMultiply</code>, <code>Key.NumpadDivide</code>, <code>Key.NumpadDecimal</code>, <code>Key.NumpadEnter</code></p></td>
</tr>
<tr>
<td style="text-align: left;"><p>Mouse</p></td>
<td style="text-align: left;"><p>Button</p></td>
<td style="text-align: left;"><p><code>Mouse.LeftButton</code>, <code>Mouse.RightButton</code>, <code>Mouse.MiddleButton</code>, <code>Mouse.BackButton</code>, <code>Mouse.ForwardButton</code></p></td>
</tr>
<tr>
<td style="text-align: left;"><p>Mouse</p></td>
<td style="text-align: left;"><p>Axis</p></td>
<td style="text-align: left;"><p><code>Mouse.Axis</code> (2D motion), <code>Mouse.Axis.X</code>, <code>Mouse.Axis.Y</code>, <code>Mouse.Scroll</code></p></td>
</tr>
<tr>
<td style="text-align: left;"><p>Gamepad</p></td>
<td style="text-align: left;"><p>Button</p></td>
<td style="text-align: left;"><p><code>Gamepad.FaceBottom</code> (A/Cross), <code>Gamepad.FaceRight</code> (B/Circle), <code>Gamepad.FaceLeft</code> (X/Square), <code>Gamepad.FaceTop</code> (Y/Triangle), <code>Gamepad.LeftShoulder</code>, <code>Gamepad.RightShoulder</code>, <code>Gamepad.LeftStickPress</code>, <code>Gamepad.RightStickPress</code>, <code>Gamepad.DPad.Up</code>, <code>Gamepad.DPad.Down</code>, <code>Gamepad.DPad.Left</code>, <code>Gamepad.DPad.Right</code>, <code>Gamepad.Start</code>, <code>Gamepad.Select</code></p></td>
</tr>
<tr>
<td style="text-align: left;"><p>Gamepad</p></td>
<td style="text-align: left;"><p>Axis</p></td>
<td style="text-align: left;"><p><code>Gamepad.LeftTrigger</code>, <code>Gamepad.RightTrigger</code>, <code>Gamepad.LeftStick</code> (2D), <code>Gamepad.LeftStick.X</code>, <code>Gamepad.LeftStick.Y</code>, <code>Gamepad.RightStick</code> (2D), <code>Gamepad.RightStick.X</code>, <code>Gamepad.RightStick.Y</code></p></td>
</tr>
<tr>
<td style="text-align: left;"><p>Gyro</p></td>
<td style="text-align: left;"><p>Axis</p></td>
<td style="text-align: left;"><p><code>Gyro.Pitch</code>, <code>Gyro.Yaw</code>, <code>Gyro.Roll</code></p></td>
</tr>
</tbody>
</table>

1.  **Keys are positions, not characters.** A `Key.*` identifier names the key at that position on a US QWERTY layout, whatever the player’s layout prints on it: `Key.W`, `Key.A`, `Key.S`, `Key.D` are the same four keys on an AZERTY keyboard. `Key.0` to `Key.9` are the digit row; the numeric keypad has its own identifiers.

2.  **On these devices a gesture is not an input.** A double click, a tap or a hold is the `TriggerBehavior` of the Action (§11.2) or the `HoldThreshold` of the binding (§11.5), applied to a catalogued input. There is no identifier such as `Mouse.LeftButton.Double`.

3.  **Touch is not catalogued in this version.** A `Touch` identifier follows the same notation and starts with `Touch.`: for example `Touch.Tap`, `Touch.Swipe`, and on-screen controls the title defines, such as `Touch.Button.Hint` or `Touch.Region.Left`.

4.  **Other hardware uses `Custom`.** VR controllers, flight sticks, steering wheels and keys outside the catalogue use `Device: Custom` with a `CustomDeviceName`; their identifiers are the title’s own.

Implementations MUST bridge canonical Device Input identifiers to their engine-specific equivalents at runtime.

### 11.5 Input Mappings

A Mapping binds one or more Device Inputs to an Action, within an Action Set and optional platform context. This is the core data file that designers author to define "what button does what."

``` yaml
ActionSet: OnFoot
Platform: PC
Bindings:
  - Action: Fire
    Inputs:
      - Device: Mouse
        Input: Mouse.LeftButton

  - Action: Move
    CompositeInputs:
      Up:
        Device: Keyboard
        Input: Key.W
      Down:
        Device: Keyboard
        Input: Key.S
      Left:
        Device: Keyboard
        Input: Key.A
      Right:
        Device: Keyboard
        Input: Key.D

  - Action: Look
    Inputs:
      - Device: Mouse
        Input: Mouse.Axis.X
      - Device: Mouse
        Input: Mouse.Axis.Y
    Modifiers:
      - MouseSensitivity
```

#### Binding Types

*Simple binding*: A single Device Input maps to an Action. The most common case.

*Chord binding*: When the bound Action’s value type is `Digital`, multiple Device Inputs in the `Inputs` array must all be active simultaneously for the binding to fire. Used for modifier keys (Shift+1 for an alternate ability slot). When a chord and a simple binding share an input, the chord SHOULD have a higher `Priority` to avoid the simple binding firing first.

*Axis binding*: When the bound Action’s value type is `Axis2D` or `Axis3D`, the `Inputs` array is not a chord. Its entries supply the components of the Action’s value in declaration order — the first entry is X, the second Y, the third Z — and each component is read independently every frame, so an entry at rest contributes zero and does not prevent the binding from producing a value. The array MUST contain either one entry per component (two for `Axis2D`, three for `Axis3D`), each naming a single-axis input such as `Mouse.Axis.X` or `Gamepad.LeftStick.Y`, or exactly one entry naming an input that already reports a vector of that size, such as `Gamepad.RightStick`. This is what makes the `Look` binding above a 2D look vector and not a chord. The composed vector is the raw value that enters the binding’s `Modifiers` pipeline (§11.6). An `Axis1D` Action takes its value from a single entry.

*Composite binding*: The `CompositeInputs` object composes multiple digital inputs into an axis value. The directional slots (`Up`, `Down`, `Left`, `Right`, `Forward`, `Backward`) map to a normalized vector suitable for Axis2D or Axis3D actions. This is how WASD keys produce a 2D movement vector on keyboard.

#### Platform Filtering

When `Platform` is set, the mapping only applies on that platform. Implementations SHOULD resolve platform at load time and discard non-matching mappings. When `Platform` is omitted, the mapping applies universally.

Multiple mapping files MAY target the same Action Set with different platforms, providing platform-specific defaults:

- `input_mapping_onfoot_pc.yaml` — keyboard + mouse bindings

- `input_mapping_onfoot_gamepad.yaml` — gamepad bindings

#### Rebinding

Bindings with `bIsRebindable: true` (the default) SHOULD be modifiable at runtime through the remapping interface (see §11.8). Bindings with `bIsRebindable: false` are fixed and MUST NOT appear in the player’s controls settings screen.

### 11.6 Input Modifiers

An Input Modifier is a reusable processing step applied to raw input values as they flow through the mapping pipeline. Modifiers are standalone entities referenced by name — not inline configuration — enabling sharing across mappings and integration with player settings screens.

| Modifier Type | Description |
|----|----|
| DeadZone | Clamps values below `InnerThreshold` to zero and above `OuterThreshold` to 1.0. Shape is `Axial` (per-axis) or `Radial` (magnitude of 2D vector). |
| Sensitivity | Linear multiplier applied to the value. Per-axis multipliers available for 2D actions. |
| ResponseCurve | Non-linear response curve. Types: `Linear`, `Exponential` (with `Exponent`), `SCurve`, `Custom` (with explicit `CurvePoints`). |
| AxisInvert | Inverts one or more axes (`InvertX`, `InvertY`). |
| AxisScale | Scales axes by arbitrary factors (`ScaleX`, `ScaleY`, `ScaleZ`). |
| AxisSwizzle | Reorders axes (e.g. `SwizzleOrder: "YXZ"` swaps X and Y). |
| RadialScaling | Normalizes input to a maximum radius, clamping to the unit circle. |
| Normalize | Normalizes the input vector to unit length. |
| TriggerThreshold | Converts an analog value to digital: values above `PressThreshold` count as pressed. |
| Clamp | Clamps the value between `Min` and `Max`. |
| Custom | Engine-specific implementation via `CalculatorClass`. |

``` yaml
Name: StickDeadzone
Type: DeadZone
Params:
  InnerThreshold: 0.15
  OuterThreshold: 0.95
  DeadZoneShape: Radial
UserConfigurable: true
Metadata:
  DisplayName: Stick Dead Zone
```

#### Pipeline Processing

Modifiers in a binding’s `Modifiers` array are processed in order — the output of each modifier feeds into the next. The pipeline runs every frame for axis-type actions and on input events for digital actions.

A typical gamepad stick pipeline:

1.  Raw stick position → `DeadZone` (eliminate drift) → `RadialScaling` (normalize to unit circle) → processed value reaches the Action.

A typical mouse look pipeline:

1.  Raw mouse delta → `Sensitivity` (user-configurable multiplier) → processed value reaches the Action.

#### User-Configurable Modifiers

When `UserConfigurable` is `true`, the runtime SHOULD expose the modifier’s parameters in the player’s settings screen (e.g. a sensitivity slider, an invert-Y toggle, a dead zone adjustment). The modifier’s `Metadata.DisplayName` provides the label for the settings UI.

### 11.7 Input Buffering

Input buffering allows players to queue inputs during animations or recovery frames. The buffer configuration is specified per Action Set (see §11.3) or globally:

``` typescript
struct InputBufferConfig {
  /** Enable input buffering */
  Enabled: boolean;

  /** Buffer window in seconds */
  BufferWindow: float;

  /** Maximum buffered inputs */
  MaxBufferSize: number;
}
```

When input buffering is enabled:

1.  Input arrives during "blocked" state (animation, recovery)

2.  Input is stored in buffer with timestamp

3.  When block ends, buffered inputs are processed in order

4.  Expired inputs (beyond buffer window) are discarded

``` typescript
function ProcessBufferedInputs(actionSet: ActionSet): void {
  const config = actionSet.InputBuffer ?? this.GlobalBufferConfig;
  if (!config.Enabled) return;

  const now = GetCurrentTime();

  // Remove expired inputs
  this.InputBuffer = this.InputBuffer.filter(
    input => now - input.Timestamp < config.BufferWindow
  );

  // Process valid inputs
  for (const input of this.InputBuffer) {
    if (TryActivateAbilityByInputID(input.ActionName)) {
      break;  // Successfully activated, stop processing
    }
  }

  this.InputBuffer.Clear();
}
```

Buffered inputs MUST only be processed if the Action Set that contains their Action is still active when the buffer is drained.

### 11.8 Remapping Support

Input mappings SHOULD be externalizable and modifiable at runtime:

``` typescript
interface IInputMapper {
  /** Get the active bindings for an action */
  GetBindingsForAction(action: ActionName): Binding[];

  /** Remap a binding to a new device input */
  RemapBinding(action: ActionName, oldInput: DeviceInput, newInput: DeviceInput): void;

  /** Reset all bindings to defaults for an action set */
  ResetToDefaults(actionSet: ActionSetName): void;

  /** Save current mappings to persistent storage */
  SaveMappings(): void;

  /** Load saved mappings from persistent storage */
  LoadMappings(): void;
}
```

Implementations MUST respect the `bIsRebindable` flag on bindings. Only bindings with `bIsRebindable: true` SHOULD be presented in the controls settings UI and accepted by `RemapBinding`.

When a player remaps a binding, the runtime SHOULD check for conflicts (two bindings in the same Action Set using the same Device Input) and either warn the player or swap the conflicting binding.

### 11.9 Input Routing

The sections above say what a device input becomes. This one says which GC receives it: the "owning GC" of §11.3.

1.  **Local players.** A runtime has zero or more *local players*, numbered from `0`. The number is the player’s `PlayerIndex`. Each device feeds one local player; how devices are assigned to players is the runtime’s concern.

2.  **Controlled GC.** A local player controls at most one GC at a time, and a GC is controlled by at most one local player. A scene placement with `PlayerIndex: n` (§18.2) is the GC that player `n` controls once the scene is loaded. Title code MAY give a player another GC at any time: a respawn, a vehicle, a possessed creature.

3.  **What control means.** The Action Sets of a player are activated from the tags of the GC it controls (§11.3). When one of the player’s Actions triggers, that GC attempts to activate each of its grants whose `InputID` names the Action (§4.6).

4.  **GCs nobody controls.** A GC that no local player controls receives no input. Its grants MAY still carry an `InputID`: its abilities are activated by code (AI, title logic), so one controller configuration serves a player and a bot.

5.  **Not state.** Which GC a player controls is not GC state. It is not saved (§14), and it says nothing about affiliation (§17.2): a bot on the player’s side is not controlled by the player.

6.  **Networked titles.** `PlayerIndex` numbers the players of one machine. Which machine’s player controls which GC is decided by the title’s session logic; a placement’s `PlayerIndex` is then the default for a single machine.
