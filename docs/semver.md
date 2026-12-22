# semver (npm): default limits, tested

> Measured 2026-12-21 by running the program until it broke. semver.valid().
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest version string

**256 characters** in version 7.8.6.
Past that: No error. valid() returns null. **This one is silent.**

- Counted: Characters in the whole version.
