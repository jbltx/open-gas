## 4. Gameplay Controller (GC)

### 4.1 Responsibilities

The Gameplay Controller is the central hub for all gameplay ability logic. A GC implementation MUST:

1.  Maintain collections of granted Abilities, active Effects, and owned Tags

2.  Manage one or more AttributeSets

3.  Process Ability activation requests

4.  Apply and remove Gameplay Effects

5.  Dispatch events for state changes

6.  Support network replication (if applicable)

### 4.2 Ownership Model

The GC implements a dual-actor ownership model:

Owner Actor  
The logical owner of the GC. The Owner is responsible for:

- GC lifecycle management

- Network authority

- Persistence across possession changes

Avatar Actor  
The world representation associated with the GC. The Avatar provides:

- Spatial position for targeting

- Animation and physics integration

- Visual representation

#### Same-Actor Configuration

For simple entities (AI-controlled enemies, destructible objects), the Owner and Avatar MAY be the same Actor:

``` mermaid
flowchart TB
    accTitle: Shared owner and avatar
    accDescr: An AI enemy contains a Gameplay Controller whose owner and avatar both reference that same enemy.
    subgraph Enemy[AI Enemy]
        GC["Gameplay Controller<br/>Owner: this<br/>Avatar: this"]
    end
```

#### Split-Actor Configuration

For player-controlled characters in networked games, the Owner and Avatar SHOULD be separate to ensure GC persistence across respawns:

``` mermaid
flowchart LR
    accTitle: Separate owner and avatar
    accDescr: The Player State persists for the entire session and owns the Gameplay Controller. Its avatar reference points to the Player Character, which is destroyed on death.
    subgraph Owner[Player State]
        GC["Gameplay Controller<br/>Owner: this<br/>Persists entire session"]
    end
    GC -->|Avatar reference| Avatar["Player Character<br/>(destroyed on death)"]
```

### 4.3 Lifecycle

#### Initialization Sequence

1.  GC is instantiated on Owner Actor

2.  AttributeSets are registered with GC

3.  Owner and Avatar references are set

4.  Initial Abilities are granted

5.  The configuration’s `OwnedTags`, if any, are granted through one runtime-generated `Infinite` Effect (§9.7) that lasts for the GC’s lifetime

6.  Initial Effects are applied

7.  Replication is configured (if networked)

A grant the runtime refuses at step 4 — an ability with an extension task the runtime does not implement (§10.7), or with a cost or cooldown effect of the wrong kind (§8.3) — does not stop the initialisation. The GC is created without that ability, the runtime reports the ability and the reason, and an attempt to activate it fails the Granted check (§8.3 check 1). Everything that does not involve the ability behaves as if the configuration had not listed it. The same holds for a grant made later with `GrantAbility`: it returns an invalid handle and changes nothing.

`OwnedTags` in a controller configuration therefore means "tags this GC always has". They are re-created from the configuration every time the GC is initialised and are never part of a saved snapshot (§14).

#### Possession Handling

When Avatar possession changes:

1.  Previous Avatar reference is cleared

2.  Active Effects targeting Avatar location are re-evaluated

3.  New Avatar reference is set

4.  Avatar-dependent Abilities are re-validated

#### Destruction Cleanup

1.  Every active attempt is cancelled, in the order the attempts were activated, and every pending attempt is retired (§8.6 case 4, §8.8.1)

2.  All active Effects are removed

3.  The granted Abilities that remain are revoked

4.  Event subscriptions are cleared

5.  Network replication is terminated

### 4.4 Interface Specification

Implementations SHOULD provide an interface for GC discovery:

``` typescript
interface GameplayControllerProvider {
  /**
   * Returns the Gameplay Controller associated with this entity.
   * @returns The GC instance, or null if not available
   */
  GetGameplayController(): GameplayController | null;
}
```

Actors participating in the ability system MUST implement this interface or provide an equivalent discovery mechanism.

### 4.5 Public API

The following methods define the core GC interface:

#### Effect Context Creation

``` typescript
/**
 * Creates a new Effect Context for outgoing effects.
 * @returns A handle to the new context
 */
MakeEffectContext(): EffectContextHandle;
```

#### Effect Spec Creation

``` typescript
/**
 * Creates an Effect Spec for application.
 * @param effectClass - The Effect definition to instantiate
 * @param level - The level at which to apply the effect
 * @param context - The effect context handle
 * @returns A handle to the new spec
 */
MakeOutgoingSpec(
  effectClass: GameplayEffectClass,
  level: number,
  context: EffectContextHandle
): EffectSpecHandle;
```

#### Effect Application

``` typescript
/**
 * Applies an effect to this GC's owner.
 * @param spec - The effect spec to apply
 * @param predictionKey - Optional prediction key for client-side prediction
 * @returns Handle to the active effect, or invalid handle if application failed
 */
ApplyGameplayEffectToSelf(
  spec: EffectSpecHandle,
  predictionKey?: PredictionKey
): ActiveEffectHandle;

/**
 * Applies an effect to a target GC.
 *
 * NETWORKED ENVIRONMENTS: A call originating on a client is speculative.
 * The server MUST validate instigator authority, ability ownership, target
 * reachability, and effect-class whitelist before executing the authoritative
 * application. See §13.7 for the full validation pipeline.
 *
 * @param target - The target GC
 * @param spec - The effect spec to apply
 * @param predictionKey - Optional prediction key for client-side prediction
 * @returns Handle to the active effect, or invalid handle if application failed
 */
ApplyGameplayEffectToTarget(
  target: GameplayController,
  spec: EffectSpecHandle,
  predictionKey?: PredictionKey
): ActiveEffectHandle;
```

#### Effect Removal

``` typescript
/**
 * Removes one active (or queued) effect instance. Each instance has its
 * own handle (§9.6); to remove every instance of an effect, remove each
 * handle or use RemoveActiveEffectsByName.
 * @param handle - Handle to the effect instance
 * @returns True if removal succeeded
 */
RemoveActiveGameplayEffect(handle: ActiveEffectHandle): boolean;

/**
 * Removes every active and queued instance of the named effect on this GC.
 * @returns The number of instances removed
 */
RemoveActiveEffectsByName(effectName: string): number;

/**
 * Number of instances (running and queued) of the named effect on this GC (§9.6).
 */
GetEffectInstanceCount(effectName: string): number;
```

#### Ability Management

``` typescript
/**
 * Grants an ability to this GC.
 * @param abilityClass - The ability class to grant
 * @param level - Initial ability level
 * @param inputID - Optional input binding
 * @returns Handle to the granted ability spec
 */
GrantAbility(
  abilityClass: GameplayAbilityClass,
  level: number = 1,
  inputID?: InputID
): AbilitySpecHandle;

/**
 * Attempts to activate an ability.
 * @param handle - Handle to the ability spec
 * @param target - Optional target data the activation carries: the target of the
 *                 range check (§8.3) and the supplied target of its tasks (§10.8)
 * @returns True if activation succeeded
 */
TryActivateAbility(handle: AbilitySpecHandle, target?: GameplayController): boolean;

/**
 * Attempts to activate one grant of the named ability: its grants in grant order
 * (§8.1), stopping at the first that activates (§8.3).
 * @param abilityName - The ability's Name
 * @param target - As for TryActivateAbility
 * @returns True if one grant activated
 */
TryActivateAbilityByName(abilityName: string, target?: GameplayController): boolean;

/**
 * Removes a grant. Its active attempts are cancelled and its pending attempts
 * retired first (§8.6 case 5, §8.8.1). A grant an effect instance holds is not
 * removed this way: the call returns false and changes nothing (§9.8).
 * @param handle - Handle to the ability spec
 * @returns True if the grant was removed; false for a handle the GC does not hold
 *   or a grant an effect instance holds
 */
RemoveAbility(handle: AbilitySpecHandle): boolean;

/**
 * The grants of this GC, in grant order (§8.1). Reading them changes nothing.
 */
GetGrantedAbilities(): AbilitySpec[];
```

### 4.6 Configuration

The schema `gameplay_controller` describes a GC *configuration*: `Name`, `OwnerActor`, `AvatarActor`, `AttributeSets` (set names and Base Values), `GrantedAbilities` (`AbilityClass`, `Level`, `InputID`), `StartupEffects` (the *startup effects*), `OwnedTags`, `Team`, `ReplicationMode` and `Metadata`. It is what a GC is created from: what a genre pack ships and what a scene placement (§18.2) references by `Name`.

A controller configuration holds no saved state: the state of a running GC is saved as a `gc_snapshot` document, and that of a world as a `world_save` document (§14).

`Name` is required and identifies the configuration. A `StartupEffects` entry names an `EffectClass` and optionally a `Level` (`1` when absent): the effect is applied at initialisation step 6, in listed order. A scene placement’s `StartupEffects` take the same entries and are applied after these, once the placement’s `StartupTags` are granted (§18.2, rule "Startup state order").

`Team` is the team every GC created from the configuration is on, unless a scene placement or the creating code names another (§17.2). It decides who is `Allied`, `Hostile` and `Neutral` to the GC in spatial queries, and it is never part of a save (§14).

`ReplicationMode: None` declares a GC that is never replicated — a server-only or single-player GC. The replication modes of §13.2 apply only to GCs that replicate; `None` is the absence of one.
