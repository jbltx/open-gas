// The task classes of §10.7. A task `Type` is in exactly one class.

/** The core gameplay tasks: every runtime implements them (§10.8). */
export const CORE_TASK_TYPES = [
  'WaitDelay',
  'WaitInputRelease',
  'WaitGameplayEvent',
  'WaitTagAdded',
  'WaitTagRemoved',
  'ApplyEffectToOwner',
  'RemoveEffectFromOwner',
  'ApplyEffectToTarget',
  'ApplyEffectToActorsInRadius',
  'WaitAny',
] as const;

/** The presentation tasks: a runtime without one completes it at once (§10.7). */
export const PRESENTATION_TASK_TYPES = [
  'PlayMontage',
  'PlayMontageAndWait',
  'SpawnProjectile',
  'WaitTargetData',
  'WaitConfirm',
] as const;

export type TaskClass = 'core' | 'presentation' | 'extension';

/**
 * The class of a task `Type` (§10.7). Any type that is neither core nor presentation
 * is an extension task: a runtime that does not implement it refuses to grant the
 * ability. A mistyped name is an extension task too.
 */
export function taskClass(type: string): TaskClass {
  if ((CORE_TASK_TYPES as readonly string[]).includes(type)) return 'core';
  if ((PRESENTATION_TASK_TYPES as readonly string[]).includes(type)) return 'presentation';
  return 'extension';
}
