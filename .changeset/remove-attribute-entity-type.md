---
'ugas': patch
---

[Removed] The `attribute` entity type. `schemas/attribute.json` and `schemas/attribute.yaml` are gone, and UGAS has ten entity schemas.

A Gameplay Controller holds an Attribute only as a member of an Attribute Set it registers (§6.2), so an attribute written as a document of its own could not be used by anything: the reference checker has reported every such document since the last release. An Attribute is written as an entry of an Attribute Set's `Attributes`, whose shape is unchanged (§5.7).

What changes for a consumer:

- A document whose `$schema` ends in `attribute.json` is no longer an entity. `check_example_references.py` and `checkReferences` in `@ugas/spec` report it as `$schema 'attribute' is not a UGAS entity schema`, in place of the "declared outside any attribute set" message.
- `@ugas/spec`: `ENTITY_TYPES`, `SCHEMA_IDS`, `schemas`, the bundle and `EntityByType` have no `attribute` entry, and `@ugas/spec/types` no longer exports `Attribute`. Use `AttributeSet`, whose `Attributes` entries have that shape.
- Conformance: `valid/attribute_resource.yaml` is removed, and the three invalid attribute fixtures now state the same faults on a member of an attribute set (`attribute_set_member_*.yaml`).
- To migrate a standalone attribute document, move its fields, without `$schema`, into the `Attributes` list of the set that owns it.
