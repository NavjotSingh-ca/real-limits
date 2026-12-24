# Mosquitto (MQTT): default limits, tested

> Measured 2026-12-23 by running the program until it broke. Only a listener and anonymous access set.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest message

**268,435,450 bytes** in version 2.0.20. (256 MB)
Past that: It cannot be sent, because an MQTT packet can be 256 MB at most. The client library raises an error.

- Counted: Bytes in one message.
- Versions: 2.0.20 (conda-forge): 268,435,450; 2.0.18 (Ubuntu 24.04 package): 268,435,450

## Longest topic

**65,535 bytes** in version 2.0.20. (64 KB)
Past that: It cannot be sent, because MQTT keeps the length in two bytes. The client library raises an error.

- Counted: Bytes. This one belongs to the MQTT protocol.
- Versions: 2.0.20 (conda-forge): 65,535; 2.0.18 (Ubuntu 24.04 package): 65,535

## Levels in a topic

**201 levels** in version 2.0.20.
Past that: the broker closes the connection.

- Counted: Parts separated by /.
- Versions: 2.0.20 (conda-forge): 201; 2.0.18 (Ubuntu 24.04 package): 201

## Longest client ID

**65,535 bytes** in version 2.0.20. (64 KB)
Past that: It cannot be sent, because MQTT keeps the length in two bytes. The client library raises an error.

- Counted: Bytes. This one belongs to the MQTT protocol.
- Versions: 2.0.20 (conda-forge): 65,535; 2.0.18 (Ubuntu 24.04 package): 65,535
