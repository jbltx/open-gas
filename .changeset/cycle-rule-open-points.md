---
'ugas': patch
---

[Fixed] The dependency cycle rule now says that a live magnitude on a periodic effect's `Multiply` modifier is live and counts (§9.4.2), and that a restore brings back the dependencies of restored instances without running the application tests again (§14.4).
