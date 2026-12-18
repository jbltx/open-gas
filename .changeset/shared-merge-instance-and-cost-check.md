---
'ugas': patch
---

[Changed] Two cases the text left open.

- **A `RunInMerge` instance shared by several callers** (§9.6, §17.4). Every application that merged refers to the one instance, and nothing counts them, so removing it through any handle removes it for all. A GC inside two overlapping regions that list the same `RunInMerge` effect loses the effect when it leaves the first. The behaviour is unchanged and now stated; an effect listed by regions that can overlap, or that an ability also applies, SHOULD keep the default `RunInParallel`, under which each region owns its instance.
- **A cost that cannot be worked out is not affordable** (§8.3). The cost check answers `false`, without an error, when a magnitude of the Cost effect cannot be evaluated (a missing `SetByCaller` key, a backing Attribute that is not registered) and when a Modifier of the Cost effect names an Attribute the owner does not register. The second case differs from an ordinary application, where such a Modifier is skipped (§9.1): the owner of an ability always pays its own cost, so the missing Attribute is a mistake in the data.
