// Compile-only: the published types read the way a consumer uses them. `@ugas/spec` is the
// built package itself (link.mjs puts build/ in node_modules), so every import below goes
// through its package.json: `exports` under NodeNext, `types` + `typesVersions` under node10.
import { VERSION, SCHEMA_IDS, checkReferences, files, genres, type GameplayEffect, type EntityByType, type UgasEntity, type ReferenceIssue, type GenrePack } from '@ugas/spec';
import { checkReferences as fromSubpath } from '@ugas/spec/references';
import type { AttributeSet } from '@ugas/spec/types';

const effect: GameplayEffect = {
  $schema: SCHEMA_IDS.gameplay_effect,
  Name: 'GE_Damage',
  DurationPolicy: 'Instant',
  Modifiers: [{ Attribute: 'Health', Operation: 'Add', Magnitude: { Type: 'ScalableFloat', Value: -10 } }],
};
const vitals: EntityByType['attribute_set'] = { Name: 'Vitals', Attributes: [{ Name: 'Health', DefaultBaseValue: 100 }] } as AttributeSet;
const all: UgasEntity[] = [effect, vitals];
const issues: ReferenceIssue[] = checkReferences(all.map((entity) => ({ path: 'x', entity })));
fromSubpath([]);
const v: string = VERSION;
const n: number = files({ kind: 'schema' }).length;
const packs: GenrePack[] = genres();
const entityPath: string | undefined = packs[0]?.entities[0]?.path;
// @ts-expect-error DurationPolicy is an enum
const bad: GameplayEffect = { Name: 'x', DurationPolicy: 'Sometimes' };
void [issues, v, n, packs, entityPath, bad];
