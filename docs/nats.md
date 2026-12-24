# NATS: default limits, tested

> Measured 2026-12-23 by running the program until it broke. No config file.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest message

**1,048,576 bytes** in version 2.15.4. (1 MB)
Past that: -ERR 'Maximum Payload Violation'.

- Counted: Bytes in one message.
- Setting: max_payload (1MB)
- Versions: 2.15.4 (conda-forge): 1,048,576; 2.10.7 (Ubuntu 24.04 package): 1,048,576

Fix, tested with 5,242,880:

```conf
max_payload: 8MB  # nats-server.conf
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.

## Longest subject

**4,094 characters** in version 2.15.4.
Past that: -ERR 'maximum control line exceeded'.

- Counted: Characters in a subject with no reply and a 1 digit size.
- Setting: max_control_line (4KB)
- Versions: 2.15.4 (conda-forge): 4,094; 2.10.7 (Ubuntu 24.04 package): 4,094
