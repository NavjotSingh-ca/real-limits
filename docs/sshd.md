# OpenSSH server: default limits, tested

> Measured 2026-12-23 by running the program until it broke. sshd with an empty config.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Time allowed to log in

**120 seconds** in version 9.6p1.
Past that: The connection is closed.

- Counted: Seconds from connecting to being cut off.
- Setting: LoginGraceTime (120)
