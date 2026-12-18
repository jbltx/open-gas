---
'ugas': patch
---

[Added] A scene placement says which local player controls it: `PlayerIndex` (§11.9, §18.2).

The input chapter spoke of "the owning GC" without saying which GC that is, and nothing in a scene marked the instance a player drives. A runtime had to guess, for example from a tag.

- **`PlayerIndex` on a placement.** An integer from `0`: the local player whose input is routed to the instance. A placement without one receives no input. Two enabled placements of a loaded world cannot name the same one.
- **Input routing (§11.9).** A local player controls at most one GC. Its Action Sets are activated from that GC's tags, and a triggered Action activates that GC's grants with the matching `InputID`. A GC nobody controls receives no input, so one configuration serves a player and a bot. Title code may give a player another GC at any time.
- The arena example marks `player-1` with `PlayerIndex: 0`.
