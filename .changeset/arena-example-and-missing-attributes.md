---
'ugas': patch
---

[Fixed] The arena example runs, the reference checker catches what made it unable to, and four rules the JavaScript runtime found open are stated.

The example controllers registered no `Health`, `MaxHealth` or `Mana`: those were attribute documents of their own that no set listed. The scene overrode `Health` on a goblin, the lava burned `Health`, and the fireball cost `Mana`, all on attributes nobody held, and the reference checker accepted the set.

- **Examples.** `vital_stats_attribute_set.yaml` and `spellcasting_attribute_set.yaml` replace the three attribute documents, and the controllers register them.
- **An Attribute reaches a GC only through a set (§6.2).** The checker reports an attribute document that belongs to no set.
- **An override names a registered Attribute (§18.2).** A placement whose `AttributeOverrides` names an Attribute its controller does not register is invalid, and the checker reports it.
- **A Modifier on an Attribute the target lacks is skipped (§9.1).** The rest of the effect applies. An area or region effect meets targets its author cannot list.
- **Evaluate, then write (§9.4.2).** All magnitudes of one execution are evaluated before any Modifier is written.
- **A queued instance is evaluated when it is queued (§9.4.2).** A `Snapshot` magnitude and `Duration` are fixed when the application is made; only the clocks wait for the instance to start.

**Breaking for authored data:** a set of entities with an attribute document outside any attribute set, or with an override on an unregistered Attribute, no longer passes the reference check. The Python checker and `checkReferences` in `@ugas/spec` report the same issues.

Also: a `Duration` that evaluates to a value that is not finite and greater than zero fails the application (§9.1), and `Snapshot` changes nothing on a `Duration` or an `Area.Radius` (§9.4.2).
