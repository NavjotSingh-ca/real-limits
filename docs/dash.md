# dash (sh on Debian and Ubuntu): default limits, tested

> Measured 2026-12-24 by running the program until it broke. sh -c 'exit N'.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Exit code

**255** in version 0.5.12.
Past that: No error. exit 256 becomes exit code 0. **This one is silent.**

- Counted: The N in exit N.
- Note: exit 256 becomes 0, which means success.
