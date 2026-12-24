# mawk (awk on Debian and Ubuntu): default limits, tested

> Measured 2026-12-24 by running the program until it broke. No options.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## sprintf() result

**8,190 characters** in version 1.3.4.20240123.
Past that: mawk: program limit exceeded: sprintf buffer size=8192.

- Counted: Characters.

Fix, tested with 1,000,000:

```sh
sudo apt install gawk  # gawk has no such limit
```

Before you use it: Scripts that call awk then use gawk too.
