# DNS names: default limits, tested

> Measured 2026-12-23 by running the program until it broke. As checked by dig before it sends anything.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## One part of a domain name

**63 characters** in version dig 9.18.39.
Past that: the name is not a legal name (label too long).

- Counted: Characters between two dots.

## Whole domain name

**253 characters** in version dig 9.18.39.
Past that: the name is not a legal name (ran out of space).

- Counted: Characters, dots included, without a final dot.
