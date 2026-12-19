## 14. State Persistence

### 14.1 Overview

UGAS defines a persistence protocol so that the runtime state of a Gameplay Controller — attribute Base Values, active effects, granted abilities and region memberships — can be captured, serialized, and restored. Everything else on the GC, including Current Values and owned tags, is derived from those four components on restore (§14.2). The primary use cases are:

- *Save / Load* in single-player games ("save anywhere" support)

- *Reconnection* in multiplayer — restoring a player’s GC after a disconnect

- *Server migration* — transferring authoritative GC state between server processes

- *Replay systems* — recording and replaying gameplay state at arbitrary points

A save is faithful. Take a world, capture it at an instant, restore the capture into a world created from the same data, and give both worlds the same later calls. Both MUST then produce the same later events: the same events in the same order, at the same times and with the same values, to the runtime’s time resolution (§9.3 rule 7). Two things are outside this rule: an ability that is active at the capture (§14.2), and state that belongs to the host (held input, a position the host has not reported). Random draws are inside it for a snapshot that holds its streams: a save holds the streams the later draws come from (§14.3.6). When a GC that draws is saved without its controller stream, the draws after a load are not covered.

A capture is a call made at its instant, like a region evaluation (§17.4). It closes the instant (§14.2). That is its only effect on the captured world.

Attribute Sets are the serialization boundary for attribute data (§6.1). This section defines the complementary protocol for active effect state, which is the primary source of complexity in GC persistence.

### 14.2 GC State Snapshot

A complete GC snapshot MUST contain the first three of these components, and the region memberships whenever the GC is a member of a region (absent, it is a member of none); they are the only authoritative state in it:

| Component | Content | Restoration Order |
|----|----|----|
| Attribute Sets | Base Values for every registered attribute (`SerializedAttributeSet`) | 1 — restore first |
| Active Effects | One `ActiveEffectRecord` per serialized effect instance (see §14.3) | 2 — re-apply after attributes |
| Granted Abilities | Ability class, level, input binding and handle of each grant that no effect instance holds (`SerializedAbilityGrant`) | 3 — after effects (effect-granted abilities return with their effect) |
| Region memberships | The regions the GC is a member of, and the instances each applied to it (`RegionMembership`) | 4 — after abilities |

A random stream is not a fifth component. It is part of its holder (§9.5 rule 3) and is saved on it: the controller stream on the snapshot, an effect stream on its record (§14.3.6).

The following state is *derived*. It is recomputed on restore and is never read from the snapshot:

| Derived state | Rule |
|----|----|
| Current Values | Recomputed when the restored modifiers are aggregated over the restored Base Values (§5). A snapshot MAY carry a `CurrentValue` copy per attribute for debugging and validation; a restore MUST NOT use it as input. A copy is a value of the saved state: when the capture leaves instances out (in-progress ability activations, below), it is the Current Value computed without them. A runtime that does not compute that value writes no copy in that snapshot. |
| Owned tags and their grant counts | Never serialized as independent state. Every owned tag is granted by an effect (§3.1, §9.7), so the tag container is rebuilt by re-applying the serialized effects and regenerating the runtime-generated ones (next row). A snapshot has no tag field. |
| Runtime-generated effects | Never serialized. This covers the Infinite effect an active ability generates for its `ActivationOwnedTags` (§8.1), and the Infinite effects the runtime generates from a controller’s `OwnedTags` (§4), a scene placement’s `StartupTags` (§18.2) and a region’s `GrantedTags` (§17.4). On load they are regenerated from their source: the controller configuration, the placement, and each region the snapshot lists in `Regions`. No region is evaluated at load. The effects a region applies through `AppliedEffects` are not generated: they are records like any other (§14.3). A generated effect takes no handle (§9.9), so regenerating it issues none. |
| Team | Not captured. A GC’s `Team` is part of what it is created from (§17.2): a restored GC takes it from its configuration or placement again. A world save names the team of an instance that is not a placement of its scene (§14.6). |
| In-progress ability activations | Not captured. A snapshot holds no ability in progress. It holds the state the GC would have if every active attempt had been cancelled at the capture instant (§8.6). The capture computes that state without changing the GC: the captured GC goes on with its abilities active. No attempt and no task state is written, and every grant is restored inactive. For each active attempt the snapshot leaves out its `ActivationOwnedTags` effect, and every running and waiting instance of each effect named by a `RemoveEffectFromOwner` task after the attempt’s waiting task. Those are the cleanup tasks a cancel runs (§10.7 rule 5): `RemoveEffectFromOwner` is the only one in the core vocabulary. Everything else is captured as it stands: the cost and cooldown effects applied at Commit, and every effect a task applied that no remaining cleanup task removes (§10.7 rule 4). Cancelling an attempt removes no grant, so the grants of a running instance stay; an instance that is left out is left out with the grants it holds (§9.8). An attempt that has not committed (§8.8.5) has applied nothing and leaves nothing out. End handlers and the cleanup of extension tasks are code and do not run at the capture: a title whose own code must run when an ability stops cancels the ability before it captures. No activation stream is written: it ends with its attempt, and every effect the attempt applied holds its own stream (§9.5 rule 3). Computing the state as if cancelled draws nothing. This is the exception of §14.1: after a load the GC continues as if its abilities had been cancelled at the capture, with no event. A world capture computes this state for the whole world at once, and every derived copy in the save (`CurrentValue`, `SourceLastValues`) is of that state (§14.6). A lone snapshot computes it for its own GC only. |
| Input | Not captured. Held inputs, the input buffer and which GC a player controls belong to the host (§11.9). After a load every input is released. |

A snapshot captures a *closed instant*: every application, removal, periodic execution and expiry due at or before the capture time has been processed, in the order of §9.3 rule 4. A runtime that holds the events of the current instant pending MUST process them before it captures, so capturing can execute effects. An effect due to expire at the capture time has therefore expired and is not in the snapshot, and an execution due at it has fired and is counted; this is why a record’s `RemainingDuration` is greater than zero and its `PeriodElapsed` is less than its `Period` (§14.3).

A capture is made between operations, never inside one. A capture requested while the runtime has an operation open MUST be refused: it returns no snapshot and changes nothing. An operation is open inside a callback the runtime makes while it processes an application, an execution, a removal or an expiry, inside a wait’s continuation (§10.7), and between the removal of a `RunInSequence` running instance and the start of its successor (§9.6). The runtime MUST NOT finish the open work early in order to capture: that would run the rest of the instant out of order (§10.7 rule 8). A host captures between its calls, or from a notification the runtime delivers after the operation has committed. The two rules do not conflict: a capture requested inside an open operation is refused, and one requested between operations first closes the instant, so it is not a pure read.

A capture is also refused, and changes nothing, when a record’s instigator exists but has no stable identity to write (§14.3.2).

Numbers are written so that reading them gives back the same binary64 value. Not-a-number and the infinities never appear, and negative zero is written as zero. Integers written as decimal strings (handles and the `State` and `Increment` of a stream) are canonical: no leading zero, and `0` only for zero.

``` typescript
struct GCSnapshot {
  /** Monotonic snapshot version for forward-compatibility checks */
  Version: integer;

  /** Reference to the snapshotted GC */
  OwnerActorID: string;

  /**
   * Title-defined clock reading at capture (wall-clock or game time). Written only when the host gives one.
   * It is not a duration and is not in tick-time units; it is only the reference point for §14.5.
   */
  CaptureTimestamp?: number;

  /** Base Values, one entry per registered AttributeSet */
  AttributeSets: SerializedAttributeSet[];

  /** Every serialized effect instance: active or queued, never Instant, never runtime-generated */
  ActiveEffects: ActiveEffectRecord[];

  /** The greatest effect handle the GC has issued. Absent: the greatest `Handle` in `ActiveEffects`. */
  LastEffectHandle?: string;

  /** The greatest grant handle the GC has issued. Absent: the greatest grant handle in the snapshot. */
  LastGrantHandle?: string;

  /** The grants no effect instance holds, in grant order (§8.1) */
  GrantedAbilities: SerializedAbilityGrant[];

  /** The regions the GC is a member of, in the order the regions are declared (§18.3). Absent: none. */
  Regions?: RegionMembership[];

  /** The GC's controller stream (§14.3.6). Absent: the restore leaves the controller stream as it is. */
  Stream?: StreamState;
}

struct SerializedAttributeSet {
  /** AttributeSet name (§6) */
  Name: string;

  /** One entry per attribute registered in the set */
  Attributes: SerializedAttribute[];
}

struct StreamState {
  /** RNG profile name (§9.5.1): `ugas-pcg32-v1` for the reference profile */
  Profile: string;

  /** Generator state: unsigned 64-bit, as a decimal string */
  State: string;

  /** Stream increment: unsigned 64-bit and odd, as a decimal string */
  Increment: string;

  /** Raw words drawn so far. The two initialization steps are not counted. */
  Draws: integer;
}

struct SerializedAttribute {
  /** Attribute name, unique within its set */
  Name: string;

  /** Authoritative Base Value at capture */
  BaseValue: number;

  /** Debug/validation copy of the Current Value at capture. Never restored. */
  CurrentValue?: number;
}

struct SerializedAbilityGrant {
  /** `Name` of the ability definition */
  AbilityClass: string;

  /** Level of the grant (>= 1) */
  Level: integer;

  /** Input Action bound to the grant (§11.2), when it has one */
  InputID?: string;

  /** Grant handle (§8.1), written like an effect handle. Preserved across save and load. */
  Handle: string;
}

struct RegionMembership {
  /** `Name` of the region (§17.4) */
  Region: string;

  /**
   * Handles of the instances the region applied to this GC that are still running or waiting,
   * in the order it applied them. An instance that has ended is not listed.
   */
  AppliedEffects: string[];
}
```

The normative form of a snapshot is `schemas/gc_snapshot.json`, and of a world save (§14.6) `schemas/world_save.json`, with their YAML twins beside them, reproduced in Appendix B. They are state documents: a runtime writes them and no author does. A runtime that can save MUST be able to write and read this form. It MAY keep another form for its own use. A document that does not validate against its schema is `malformed` (§14.4.1); the checks that need game data or compare records are the runtime’s.

### 14.3 Active Effect Record

Each instance of a `HasDuration` or `Infinite` effect is serialized as an `ActiveEffectRecord`, with two exceptions: runtime-generated effects are never serialized (§14.2), and a title MAY strip effects it does not intend to persist (§14.3.2). Instant effects modify Base Values directly and leave no active state; they are captured implicitly via the attribute snapshot.

A record describes *one* effect instance, and each instance has its own record.

Records appear in `ActiveEffects` in this order: first the running instances, in the order they became active on the GC; then the waiting instances of `RunInSequence` queues. An instance that waited in a queue became active when it started running, not when it was applied (§9.6), and a `RunInMerge` instance keeps the place of its first application. This is the order that §9.3 rule 4 and the `Override` tie of §5.3 use. A restore that keeps it makes the restored instances execute, expire and override in the order the originals would have. The waiting records are grouped by queue: the queues in the order of their running instances in `ActiveEffects`, and inside a queue in ascending `QueueIndex` (§14.3.4). A queue with waiting instances always has a running one at a closed instant, since the next instance starts when the running one ends (§9.6).

``` typescript
struct ActiveEffectRecord {
  /** This instance's handle (§9.9), written as the decimal digits of a positive integer. Preserved across save and load. */
  Handle: string;

  /** `Name` of the GameplayEffect definition this instance was created from */
  EffectClass: string;

  /** Duration policy of the originating effect */
  DurationPolicy: "HasDuration" | "Infinite";

  /** Effect level at time of application */
  Level: integer;

  /** Stable identity of the instance's instigator. Absent: the instance has none (§14.3.2). */
  InstigatorGC?: string;

  /** `Name` of the ability that applied this instance, whenever one did (§14.3.2) */
  SourceAbility?: string;

  /** Remaining duration in tick-time units (§14.3.1). Present if and only if DurationPolicy is HasDuration. */
  RemainingDuration?: number;

  /** Periodic execution state. Present if and only if the effect has a `Period` (§14.3.3). */
  PeriodicState?: PeriodicExecutionState;

  /** Execution policy state (§14.3.4). Present if and only if the effect's policy is RunInSequence. */
  ExecutionPolicyState?: ExecutionPolicyState;

  /** Rank among the running instances of the world, in the order they became active (§14.3.5). Never on a waiting record. */
  ActivationOrder?: integer;

  /**
   * Attribute values captured at application: the Current Value each `Snapshot: true` magnitude
   * read (§9.4.2), and each `OnApplication` capture of an Execution Calculation (§9.5). Keyed by
   * the side the magnitude or capture names, then by attribute name. A `Source` entry of an
   * instance with no instigator was read from the target (§9.4.2). Live magnitudes are
   * recomputed on restore and are never stored here.
   */
  CapturedAttributes?: { Source?: Map<string, number>; Target?: Map<string, number> };

  /**
   * Last value read by each live `Source` magnitude whose instigator is another GC, keyed by
   * the backing attribute name (§14.3.2)
   */
  SourceLastValues?: Map<string, number>;

  /** SetByCaller magnitudes supplied at application time, keyed by data tag */
  SetByCallerMagnitudes?: Map<string, number>;

  /**
   * Handles of the grants this instance holds (§9.8): one for each entry of its effect's
   * `GrantedAbilities` that was granted, in declaration order, skipping the entries whose ability
   * the runtime refused (§9.8, "A refused grant"), written like `Handle`. Present if and only if
   * the instance is running and holds at least one grant.
   */
  GrantHandles?: string[];

  /** The instance's effect stream (§14.3.6). Present if and only if the effect has `Executions`. */
  Stream?: StreamState;
}
```

#### 14.3.1 Duration Encoding

`HasDuration` effects MUST serialize the time they have left as a *remaining duration*, not as an absolute wall-clock or game-time deadline. The value is expressed in the runtime’s tick-time unit — the unit the title advances the runtime by (§9.2 note): seconds for a real-time title, turn-steps for a turn-based one. It is the same unit as the effect’s authored `Duration` and `Period`.

| Field | Semantics |
|----|----|
| `RemainingDuration` | Tick time remaining at the moment of capture, greater than zero. On restore, the effect timer resumes from this value. |

This rule constrains the serialized form, not a runtime’s memory. A runtime MAY hold absolute due times internally; what it serializes is the fields of §14.3, and it MUST be able to restore from those fields alone, onto a clock other than the one the snapshot was captured on.

Rationale: absolute timestamps couple serialized state to the clock source. A remaining duration is portable across sessions, servers, and time zones. The `CaptureTimestamp` on the snapshot provides the reference point if an implementation needs to compute how much time has elapsed since capture (e.g., to expire effects during an offline period — see §14.5); converting that gap into tick-time units is the title’s responsibility.

#### 14.3.2 Provenance

`InstigatorGC` is the stable identity of the instance’s instigator (§9.9). It is written whenever the instance has an instigator that exists at capture: the GC’s own `OwnerActorID` for a self-applied instance, the other GC’s identity otherwise. It is absent in two cases only: the instance has no instigator (a region applied it, §17.4), or its instigator no longer exists. A record without `InstigatorGC` restores an instance with no instigator. A loader MUST NOT read it as self-applied. A title gives a stable identity to every GC that can instigate. A capture that would write a record whose instigator exists but has no `OwnerActorID` is refused and changes nothing (§14.2).

`SourceAbility` is the `Name` of the ability whose Commit or task applied the instance (§8.4, §10.8). It is written whenever there is one. After a `RunInMerge` re-application both fields describe the latest application (§9.6).

`SourceLastValues` holds, for each live `Source` magnitude that reads a GC other than the target, the Current Value of its backing Attribute as it was last read. It is written when the instigator is another GC, whether that GC still exists or not. An `InstigatorGC` that names no GC of the restoring world is an instigator that no longer exists: the instance is restored with no instigator, and each live `Source` magnitude keeps the value in `SourceLastValues` (§9.4.2). The value stays for the rest of the instance’s life: a later capture writes the same `SourceLastValues` again, with no `InstigatorGC`.

Of the `EffectContext` (§9.9) a record holds these fields and no other. A restored instance has no `EffectCauser`, `SourceObject` or `HitResult`. The `WorldOrigin` of an instance a region applied is again that region’s `Origin`.

No record is required to carry provenance, and a load never discards a record. A title that does not want an effect to outlive a save leaves its record out when it captures, or removes it from the document before the load. `Gameplay.Effect.Persistent` in `EffectTags` is the mark such a filter reads: this specification gives it no other meaning. A filter is title logic, and a snapshot it has changed is no longer covered by the rule of §14.1.

#### 14.3.3 Periodic Execution State

For effects with `Period` settings (§9.3), the serialization record MUST capture where the effect is within its current period cycle, so that the phase of its executions is restored exactly:

``` typescript
struct PeriodicExecutionState {
  /** Tick time elapsed since the last periodic execution (or since application, before the first); 0 <= PeriodElapsed < Period */
  PeriodElapsed: number;

  /** Scheduled executions performed: `n` of §9.3 rule 1. The execution on application is not counted. */
  ExecutionCount: integer;
}
```

On restoration:

1.  The period timer resumes from `PeriodElapsed`, counting toward the next execution at the configured `Period` interval. The next execution is therefore due `Period − PeriodElapsed` after the restore, exactly as it was at capture, and each later execution a whole number of `Period` after that one. Due times are computed from the restore time, not accumulated (§9.3 rule 1).

2.  The effect MUST NOT re-execute for the current period on load, and `ExecuteOnApplication` MUST NOT fire again. A periodic tick fires only when the resumed timer reaches the next period boundary; a tick due exactly at expiry fires before the effect is removed (§9.3).

3.  `ExecutionCount` is the `n` of §9.3 rule 1: the scheduled executions the instance has performed. The execution that `ExecuteOnApplication` adds is not counted. It needs no field: a running instance of an effect that executes on application has made it, and a waiting one has not. The activation time of the restored instance is `restore time − PeriodElapsed − ExecutionCount × Period`, on the restoring clock.

"Exactly" is to the restoring runtime’s time resolution (§9.3 rule 7), with one case the record itself MUST settle. When, at capture, the effect’s expiry is the same instant as one of its own executions, the serialized numbers MUST agree on it: `RemainingDuration` equals `(Period − PeriodElapsed) + n × Period` for that execution ($`n \ge 0`$), to the precision of the serialized numbers. A time resolution may scale with the magnitude of the clock, so a snapshot captured on an old clock can be restored onto a younger one whose resolution is finer. Two fields that agreed only within the capturing runtime’s resolution would then restore as two instants, and a final execution that fell after the expiry would be lost.

The capturing runtime obtains that equality by adjusting `RemainingDuration`. It MUST NOT adjust `PeriodElapsed`: that field sets the phase of every later execution, and moving it can reorder them against the executions of other effects.

> [!NOTE]
> This is the only coincidence a snapshot guarantees. An event of *another* effect that lies within one time resolution of such an instant, without being the same instant by that effect’s own resolution, can be ordered differently after a restore than it would have been without one. As with §9.3 rule 7, content whose outcome depends on the order of events that close together is not portable.

#### 14.3.4 Execution Policy State

The execution policy (§9.6) groups instances by their *instance key*: the pair (target GC, effect `Name`). Within one snapshot the target GC is fixed, so records with the same `EffectClass` share an instance key.

``` typescript
struct ExecutionPolicyState {
  /**
   * 0-based position of this instance in the RunInSequence queue of its instance key.
   * 0 is the running instance; higher values are waiting, in order.
   */
  QueueIndex: integer;
}
```

##### RunInParallel

Each concurrent instance is serialized as an independent `ActiveEffectRecord` with its own `Handle`, `RemainingDuration` and `PeriodicState`. No `ExecutionPolicyState` is stored. On restore, all instances resume independently with their own timers.

##### RunInSequence

The GC keeps one queue per instance key. Queued instances that are waiting (not yet active) MUST also be serialized, one record each, and every record of the queue MUST carry an `ExecutionPolicyState`. Within one instance key the `QueueIndex` values MUST be `0 .. n−1` without gaps or duplicates.

The running instance (`QueueIndex: 0`) carries its own `RemainingDuration` and `PeriodicState`. Queued instances have their full duration remaining and no period progress (`PeriodElapsed: 0`, `ExecutionCount: 0`) — they have not started — and contribute no modifiers, tags or abilities until they start. On restore, the GC reconstructs the queue in ascending `QueueIndex`, whatever the order of the records in `ActiveEffects`: the running instance resumes with its saved timer state, and queued instances wait in order.

##### RunInMerge

A merged effect is a single logical instance regardless of how many times it was applied: exactly one record per instance key, carrying the merged remaining duration (the time until the latest-ending application expires). No `ExecutionPolicyState` is stored.

#### 14.3.5 Order Across Controllers

`ActivationOrder` ranks a running instance among the instances of its world, in the order they became active: §9.3 rule 4 and the `Override` tie of §5.3 order the instances of every GC together. Only comparisons matter: the values need not be consecutive. In a world save (§14.6) every running record carries one, and no two records of the save share a value. In a snapshot captured alone it is optional, for all its running records or none. Within one snapshot the running records are in ascending `ActivationOrder`, so record order and `ActivationOrder` never disagree. A waiting record carries none: it takes its rank when it starts.

A world load ranks the restored instances by `ActivationOrder`, across all its controllers. A restore of one snapshot into a world that already runs, and not as part of a world load, does not read `ActivationOrder`: the restored instances rank after every instance already active in that world, in record order.

#### 14.3.6 Random Stream

A stream is saved with its holder, as a `StreamState` (§9.5.1): the profile, the state, the increment and the number of raw words drawn. A snapshot has no table of streams and no stream has a name. `GCSnapshot.Stream` is the GC’s controller stream. A record’s `Stream` is the effect stream of that instance (§9.5 rule 3).

A runtime whose GC has a controller stream MUST write it in `Stream`, whether or not anything has drawn from it. That includes a Seed the runtime picked because the host gave none (§9.5 rule 5): from then on it is state like any other. A snapshot without `Stream` says nothing about the controller stream: a restore leaves the controller stream of the GC it is made into as it is.

A record carries `Stream` exactly when its effect has `Executions`. A waiting record carries the stream it was given when it was applied, with `Draws` `0`: it took its seed then and has executed nothing. A `RunInMerge` record carries the stream of its first application.

A snapshot holds no activation stream. No ability is in progress in a save (§14.2), an activation stream ends with its attempt, and every effect an attempt applied holds its own stream.

The next word depends on `State` and `Increment` alone. `Draws` is a count for checks and reports. `State` and `Increment` are unsigned 64-bit values written as canonical decimal strings (§14.2), never as JSON numbers (§9.5.1).

### 14.4 Restoration Protocol

Restoring a GC from a snapshot MUST follow this sequence:

1.  **Check.** Check the document as a whole (§14.4.1). Nothing below runs for a document that is refused.

2.  **Restore Attribute Base Values.** For each `SerializedAttributeSet`, set each attribute’s stored Base Value to the serialized `BaseValue`, verbatim. The value MUST NOT be clamped on load: bounds can depend on modifiers that are not restored yet, and a stored Base is only ever clamped by the Base Value write rule of §5.4. Do NOT recompute Current Values yet. Install the controller stream from `Stream`, when the snapshot has one (§14.3.6).

3.  **Re-apply Active Effects.** For each `ActiveEffectRecord`, reconstruct the `EffectSpec` from the stored `EffectClass` definition, `Level`, `SetByCallerMagnitudes`, and `CapturedAttributes`, and create its instance on the GC using the restoration overrides (handle from `Handle`, duration from `RemainingDuration`, periodic state from `PeriodicState`, queue position from `ExecutionPolicyState`, stream from `Stream`, grant handles from `GrantHandles`). Modifiers are added, Tags are granted and Abilities are granted exactly as for a normal application, but timers are initialized from the serialized state rather than from the effect’s configured values, and the application-time side effects listed below are suppressed. A running record’s grants take the handles of its `GrantHandles`, in declaration order; which entries grant is computed again from the content, as at an application (§9.8). A waiting record makes no grant (§9.8). After a restore the GC issues handles above `LastEffectHandle`. Handles the GC issued between the capture and a restore of it into the same GC belong to the state the restore replaces: the title drops them, like every other reference into that state. The GC may issue those numbers again, since a save, then a restore, then an application must write what a fresh process loading that save would write (§14.1): a restore puts the GC back on the timeline of its save, and effect and grant handles are unique along the timeline the GC is on (§8.1, §9.9). No seed is drawn for a restored instance: a restore is not an application (§9.5 rule 3).

4.  **Restore Granted Abilities.** Re-grant the grants no effect instance holds (`GrantedAbilities`). Effect-granted abilities are restored automatically in step 2. Each grant takes its `Handle` again. The grants of the restored GC are in grant order by their handles (§8.1), whichever step restored them. After a restore the GC issues grant handles above `LastGrantHandle`, and may issue again, as in step 2, the grant handles issued between the capture and a restore of it into the same GC.

5.  **Regenerate runtime-generated effects and restore memberships.** Generate again, from their source, the effects that are never serialized (§14.2): the controller’s `OwnedTags` and the placement’s `StartupTags`. For each entry of `Regions`, make the GC a member of that region again: generate the region’s `GrantedTags` effect, and take the instances named by `AppliedEffects` as the instances that region applied, in that order. No region is evaluated and nothing is applied: the next evaluation is the next one the host or the runtime’s cadence makes (§17.4). No ability is active after a restore, so no `ActivationOwnedTags` effect is regenerated. A generated effect takes no handle (§9.9): regenerating it issues none and leaves `LastEffectHandle` where step 2 set it, so a run that saved and loaded issues the same handles as one that never did.

6.  **Recompute Current Values.** With all modifiers back in place, trigger a full attribute recalculation. The resulting Current Values SHOULD match the pre-save state.

7.  **Validate.** Compare each restored Current Value with the snapshot’s `CurrentValue` copy, where it has one. A difference above the runtime’s documented value tolerance refuses the load (`value-mismatch`, §14.4.1). This check belongs to the check of step 0: the GC is left exactly as it was before the restore began.

A restore replaces the state of the GC it is made into: its Base Values, every running and waiting instance, its grants and its region memberships. Activations in progress on that GC end with no event and run no task.

Restoration is not a new application. As for a prediction checkpoint (§13.8.3), restoring MUST NOT reapply Instant effects, re-consume costs, execute `ExecuteOnApplication` or the current period again, invoke gameplay callbacks, or emit cues: no burst cue is executed and no cue notification is sent for a restored effect. A restore sends no notification afterwards either. The cue counts are those of the restored instances, so a `Remove` is sent as usual when a count later goes `1 → 0`. A host that shows cues starts the looping cues of the restored state itself, from `GetActiveCues` (§12.4). Burst cues are never replayed.

Restoring active and queued effect instances restores the dependencies of their live magnitudes as they stood at capture, a queued instance’s included (§9.4.2). The application tests of §9.1, the cycle check among them, are not run again on restore: no record is tested on its own as it is re-applied. The restored state as a whole is checked once instead, at step 0: if the live magnitudes of the restored running and waiting instances, with the attribute-referenced bounds (§5.4), form a cycle (§9.4.2), the document is an invalid saved state and the load is refused (`dependency-cycle`, §14.4.1). A world load checks across all its controllers. A restore of one snapshot checks the dependencies of the world as it would be after the restore, transitively, not only the restored GC and the GCs its magnitudes read directly. A faithful save never fails this check, since every application it holds was checked; an edited document, or one loaded against data whose bounds changed, can.

``` typescript
function RestoreGC(gc: GameplayController, snapshot: GCSnapshot): void {
  gc.BeginRestore();                           // suppress cues, callbacks and on-application execution

  // 1. Attributes — stored verbatim, no clamping; attr.CurrentValue is ignored
  for (const set of snapshot.AttributeSets) {
    const attrSet = gc.GetAttributeSet(set.Name);
    for (const attr of set.Attributes) {
      attrSet.RestoreBaseValue(attr.Name, attr.BaseValue);
    }
  }
  if (snapshot.Stream) gc.RestoreControllerStream(snapshot.Stream);   // §14.3.6

  // 2. Serialized effects — a RunInSequence queue is rebuilt in QueueIndex order
  for (const record of InQueueOrder(snapshot.ActiveEffects)) {
    const spec = ReconstructEffectSpec(record);
    gc.ApplyGameplayEffect(spec, {
      RestoredHandle: record.Handle,
      ResumeRemainingDuration: record.RemainingDuration,
      ResumePeriodicState: record.PeriodicState,
      ResumeExecutionPolicyState: record.ExecutionPolicyState,
      ResumeStream: record.Stream,               // installed as is; no seed is drawn
      RestoredGrantHandles: record.GrantHandles  // the grants of its GrantedAbilities, in order
    });
  }
  gc.SetLastEffectHandle(snapshot.LastEffectHandle ?? GreatestHandle(snapshot.ActiveEffects));

  // 3. The grants no effect instance holds
  for (const grant of snapshot.GrantedAbilities) {
    gc.RestoreGrant(grant.AbilityClass, grant.Level, grant.InputID, grant.Handle);
  }
  gc.SetLastGrantHandle(snapshot.LastGrantHandle ?? GreatestGrantHandle(snapshot));

  // 4. Runtime-generated effects come from config and placement; memberships from the snapshot, no evaluation
  gc.RegenerateRuntimeGeneratedEffects();
  for (const membership of snapshot.Regions ?? []) {
    gc.RestoreRegionMembership(membership.Region, membership.AppliedEffects);  // also generates its GrantedTags effect
  }

  // 5. Recompute
  gc.RecalculateAllAttributes();

  gc.EndRestore();                             // nothing is sent; the host reads GetActiveCues (§12.4)
}
```

`InQueueOrder` yields the running records in snapshot order, then the waiting records of each `RunInSequence` instance key in ascending `QueueIndex`.

#### 14.4.1 Invalid Saved State

A load is all or nothing. It checks the whole document before it changes anything. A document that fails a check is an *invalid saved state*. The load is refused, the target is left exactly as it was, and the runtime reports a reason from the table below that applies to the document. A world load (§14.6) is refused as a whole when any part of it is. A runtime SHOULD make the checks in the order of the table and report the first that fails; when several fail, any one of their reasons is a correct report.

| Reason | When |
|----|----|
| `unsupported-version` | `Version` is not one the runtime reads. |
| `malformed` | The document breaks a rule of its form that needs no game data: a required field is missing or has the wrong type; a `Handle` is used twice in one snapshot; the `QueueIndex` values of one `EffectClass` are not `0 .. n−1`; a waiting record has a `PeriodElapsed` or an `ExecutionCount` that is not `0`; a `Regions` entry names a handle that no record has; a region is listed twice in one snapshot’s `Regions`; a `LastEffectHandle` is below a `Handle`; a grant handle (a `GrantedAbilities` `Handle` or a `GrantHandles` entry) is used twice in one snapshot; a `LastGrantHandle` is below a grant handle of the snapshot, one in a `GrantHandles` included; a waiting record carries `GrantHandles`; a running record is listed after a waiting record (§14.3); a waiting record carries an `ActivationOrder`; some but not all running records of one snapshot carry an `ActivationOrder`; the `ActivationOrder` values of one snapshot repeat or do not ascend along its running records (§14.3.5); a `Stream` whose `State` or `Increment` is above 2^64−1, or whose `Increment` is even; a waiting record whose `Stream.Draws` is not `0` (§14.3.6). In a world save, also: a running record without an `ActivationOrder`; an `ActivationOrder` used twice in the save; an `InstanceId` used twice; a snapshot whose `OwnerActorID` is not its `InstanceId`. |
| `unknown-reference` | The document names something the restoring data does not have: an Attribute Set, an Attribute, an effect, an ability, a region, a scene, a controller configuration, a placement (a world save `Instances` entry without `Controller` names a placement of the scene, §14.6). Also an `OwnerActorID` that is not the identity of the GC restored into, and a `Stream` whose `Profile` the runtime does not implement. |
| `content-mismatch` | A record disagrees with the definition it names: another `DurationPolicy`; a `PeriodicState` on an effect without a `Period`, or none on an effect with one; a `PeriodElapsed` that is not below the `Period`; an `ExecutionPolicyState` on an effect that is not `RunInSequence`, or none on one that is; two records of one `RunInMerge` effect; a `Stream` on an effect without `Executions`, or none on one that has (§14.3.6); a running record whose `GrantHandles` are not as many as the grants its effect makes on the restoring runtime, computed again at the load (§9.8), an absent `GrantHandles` counting as none. Also a magnitude that cannot be evaluated from the record (a missing `SetByCaller` key, a missing captured value, a curve the runtime cannot resolve, §9.4.2), and a registered Attribute for which the snapshot has no Base Value. |
| `dependency-cycle` | The live magnitudes of the restored running and waiting instances, with the attribute-referenced bounds (§5.4), form a cycle (§9.4.2). |
| `value-mismatch` | A recomputed Current Value differs from the snapshot’s `CurrentValue` copy by more than the runtime’s documented value tolerance (step 6). |

Three things are not invalid. A Modifier on an Attribute the GC does not register is skipped, as on application (§9.1). An `InstigatorGC` that names no GC of the restoring world is an instigator that no longer exists (§14.3.2). An effect whose `MaxInstances` is now below the number of its records is restored whole: the tests of §9.1 are not run again.

A change of data that these checks cannot see, such as another magnitude or another `Period` value, is not detected: the restored instance follows the data it is loaded with. A title that loads saves made against other data changes the document before the load, as `AdvanceOfflineTime` does (§14.5). `CurrentValue` copies are optional in a snapshot (§14.2). A title that patches balance between save and load therefore leaves them out when it captures, or removes them from the document before the load; otherwise a patched magnitude on an active instance refuses the load (`value-mismatch`).

### 14.5 Offline Duration Advancement

For single-player games where real time passes between save and load (e.g., mobile idle games), implementations MAY advance effect timers by the elapsed time before restoring the snapshot. Serialized durations are in tick-time units (§14.3.1), so the title MUST first convert the gap between `CaptureTimestamp` and the current clock reading into that unit; a turn-based title, whose tick time does not follow the wall clock, normally advances by zero.

``` typescript
struct MissedExecution {
  Record: ActiveEffectRecord;  // the instance whose periodic execution fell in the gap
  At: number;                  // tick time after capture at which it was due (0 < At <= elapsed)
}

/**
 * `elapsed` is in tick-time units, already converted by the title. Run before RestoreGC.
 * Works on one snapshot; a world save advances each of its snapshots by the same `elapsed`.
 */
function AdvanceOfflineTime(snapshot: GCSnapshot, elapsed: number): MissedExecution[] {
  const missed: MissedExecution[] = [];
  if (elapsed <= 0) return missed;

  const survivors: ActiveEffectRecord[] = [];
  // Per RunInSequence instance key: the offset after capture at which the next queued instance starts
  const sequenceStart = new Map<string, number>();

  for (const record of InQueueOrder(snapshot.ActiveEffects)) {
    const sequenced = record.ExecutionPolicyState != null;
    const start = sequenced ? (sequenceStart.get(record.EffectClass) ?? 0) : 0;
    const step = elapsed - start;              // how long this instance ran during the gap
    const expires = record.DurationPolicy === "HasDuration" && record.RemainingDuration <= step;
    const ran = expires ? record.RemainingDuration : step;

    // Periodic executions due while it ran. One due exactly at expiry is included (§9.3).
    if (record.PeriodicState && ran > 0) {
      const period = PeriodOf(record);         // the definition's Period at record.Level
      const total = record.PeriodicState.PeriodElapsed + ran;
      const count = Math.floor(total / period);
      for (let n = 1; n <= count; n++) {
        missed.push({ Record: record, At: start + n * period - record.PeriodicState.PeriodElapsed });
      }
      record.PeriodicState.PeriodElapsed = total - count * period;   // stays below Period
    }

    if (expires) {
      // Expired during the gap: the record is dropped, and the next queued instance of a
      // sequence starts at that moment.
      if (sequenced) sequenceStart.set(record.EffectClass, start + record.RemainingDuration);
      // A region no longer holds it.
      for (const membership of snapshot.Regions ?? []) {
        membership.AppliedEffects = membership.AppliedEffects.filter((h) => h !== record.Handle);
      }
      continue;
    }
    // Instances queued behind a surviving instance never started: they advance by 0.
    if (sequenced) sequenceStart.set(record.EffectClass, elapsed);
    if (record.DurationPolicy === "HasDuration") record.RemainingDuration -= ran;
    survivors.push(record);
  }

  // Dropped records shift QueueIndex. Records that started in the gap move behind the
  // records running at capture and get an ActivationOrder when those carry one.
  snapshot.ActiveEffects = RenumberQueues(survivors);
  // Chronological; equal times keep activation (snapshot) order. An execution due at the
  // same time as an expiry precedes that expiry.
  return StableSortBy(missed, (m) => m.At);
}
```

An instance that starts during the gap becomes active then. Its record moves behind the records that were running at capture, and several such records are ordered by start time, then by their order in the snapshot. When the other running records of its snapshot carry an `ActivationOrder` (§14.3.5), it gets one too: a value above every `ActivationOrder` of the document, the world save or the lone snapshot. When they carry none, it gets none. A record that expires during the gap is dropped, and its handle is removed from the `AppliedEffects` of every `Regions` entry. It is dropped with its `GrantHandles`: those grants are gone (§9.8). A record that starts during the gap makes its grants then: it gets `GrantHandles`, one for each entry of its effect’s `GrantedAbilities` that the runtime grants, with handles above `LastGrantHandle` (or, when it is absent, above the greatest grant handle of the snapshot), ascending in declaration order, and `LastGrantHandle` moves to the greatest of them. Records that start during the gap take their grant handles in the order they start. A record that grants nothing gets no `GrantHandles`.

`AdvanceOfflineTime` works on one snapshot. A title that advances a world save (§14.6) advances every snapshot of it by the same elapsed tick time and adds that time to the save’s `Time`. Records that start during the gap, across the snapshots, take their `ActivationOrder` values by start time; at equal start times, by the order of their instances in `Instances`, then by their order in the snapshot.

Whether to execute the missed periodic executions (batch-fire the ones that fell in the gap, including those of effects that expired during it) or to discard the returned list and only keep the advanced timers is a game-design decision. The spec does not mandate either behavior; implementations SHOULD document their choice. An implementation that executes them MUST do so in the returned order — chronological, periodic executions before an expiry due at the same time, ties in activation order (§9.3, §14.3) — and adds each one to the instance’s `ExecutionCount`; one that discards them leaves `ExecutionCount` unchanged. An implementation that executes them draws from each instance’s stream as those executions would have, in the returned order. One that discards them draws nothing and leaves every `Stream` as it was.

### 14.6 World Save

A world save is the state of every GC of a world, and what they share. A world save holds no stream of its own: every stream is in the snapshot of the GC that holds it (§14.3.6).

``` typescript
struct WorldSave {
  /** Version of the save format, as in GCSnapshot */
  Version: integer;

  /** Title-defined name of the data the world was captured against. A runtime does not read it. */
  ContentVersion?: string;

  /** Title-defined clock reading at capture (§14.5). Not tick time. */
  CaptureTimestamp?: number;

  /** `Name` of the loaded scene (§18.3) */
  Scene: string;

  /** The world's tick-time clock at capture (§9.2). Never negative. */
  Time: number;

  /** Every GC of the world, in creation order (§17.2) */
  Instances: SavedInstance[];

  /** Runtime-specific data, by runtime name. A loader ignores what it does not know. */
  Extensions?: Map<string, any>;
}

struct SavedInstance {
  /** The instance's stable identity: the placement's `InstanceId` (§18.2), or the identity the title gave a spawned instance */
  InstanceId: string;

  /** `Name` of the controller configuration. Required when the instance is not a placement of the scene. */
  Controller?: string;

  /** The instance's team (§17.2). Written when the instance is not a placement of the scene and has one. */
  Team?: string;

  /**
   * The instance's anchor (§17.1), when it has one. `Rotation` is the anchor's `Orientation`,
   * a quaternion [x, y, z, w]; identity if absent, as for a placement (§18.2).
   */
  Position?: Vector3;
  Rotation?: Quaternion;

  /** The instance's state. Its `OwnerActorID` equals `InstanceId`. */
  Snapshot: GCSnapshot;
}
```

Normative:

1.  **One instant.** A world capture closes the instant once, for the whole world, then captures every GC. Every snapshot of a world save is of that instant. It computes the state as if every active attempt of the world had been cancelled, all at once (§14.2): every `CurrentValue` and `SourceLastValues` of the save is of that state.

2.  **Instances.** `Instances` lists every GC of the world, in the order they were created. That order is the GC identifier order of the restored world (§17.2). A placement of the scene that `Instances` does not list is not instantiated by the load: it was destroyed, or never enabled. An entry that is not a placement of the scene is created from its `Controller` and `Team`. An entry without `Controller` is read as a placement: when the scene has no placement of that `InstanceId`, the load is refused (`unknown-reference`, §14.4.1). A writer does not write `Controller` or `Team` on an entry that is a placement, and a loader ignores them there. A runtime MUST support both: a placement that is not listed, and an entry that is not a placement. An instance the load creates from `Controller` and `Team` gets the configuration’s `OwnedTags` effect and no `StartupTags` effect, since it has no placement. No instance, placement or not, has its startup effects applied or its startup abilities granted again by a load.

3.  **Order.** Every running record carries an `ActivationOrder` (§14.3.5). The load ranks the restored instances of all the controllers by it.

4.  **Offline time.** A world save may be advanced before it is loaded, every snapshot by the same time (§14.5).

5.  **Load.** A world load checks the whole document first, every snapshot included, and is refused as a whole when any part of it is (§14.4.1). It then replaces the state of the world: the world’s clock is set to `Time`, each instance takes its anchor and is restored from its snapshot (§14.4), and memberships come from the snapshots. No region is evaluated and no event is emitted (§18.3). What the world held before the load plays no part in the result. A GC the host keeps outside the world is not restored by the load, and its own state stays as it is. Seen from it, every instance the load replaced no longer exists, and what this specification says of a GC that no longer exists applies (§9.9 for an instigator, §10 "Target selection" for a supplied target). An effect on it that one of them instigated has no instigator (§9.9), and each of its live `Source` magnitudes keeps the value it last read before the load (§9.4.2), not a value of the capture. It is not linked to the restored instance of the same identity.

6.  **Not in a world save.** Input, and which GC a player controls (§11.9). Abilities in progress (§14.2). `Team` and `PlayerIndex` of a placement, which come from the scene again.
