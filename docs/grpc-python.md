# gRPC in Python (grpcio): default limits, tested

> Measured 2026-12-23 by running the program until it broke. grpc.server() and an insecure channel. The other side had its own limit switched off.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest metadata

**8,094 characters** in version 1.86.1.
Past that: RESOURCE_EXHAUSTED: received metadata size exceeds hard limit (value length 16384 vs. 16384).

- Counted: Characters in one metadata value sent to a server.
- Setting: grpc.max_metadata_size (8192) and grpc.absolute_max_metadata_size (16384)
- Note: Above 8,192 bytes in total, requests are refused at random, more and more often, and always from 16,384. About 630 bytes of other metadata count too. To be safe, stay under 7,500. Measured twice: 8,094 and 8,314. The lower one is shown.

Fix, tested with 100,000:

```python
grpc.server(pool, options=[('grpc.max_metadata_size', 1024 * 1024), ('grpc.absolute_max_metadata_size', 1024 * 1024)])
```

Before you use it: Every request may now use up to this much memory, so raise it only as far as you need.

## Largest message a server accepts

**4,194,304 bytes** in version 1.86.1. (4 MB)
Past that: RESOURCE_EXHAUSTED: SERVER: Received message larger than max (4194305 vs. 4194304).

- Counted: Bytes in one message.
- Setting: grpc.max_receive_message_length (4 MB)

Fix, tested with 20,971,520:

```python
grpc.server(pool, options=[('grpc.max_receive_message_length', 50 * 1024 * 1024)])
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.

## Largest message a client accepts

**4,194,304 bytes** in version 1.86.1. (4 MB)
Past that: RESOURCE_EXHAUSTED: Stream removed (CLIENT: Received message larger than max (4194305 vs. 4194304)).

- Counted: Bytes in one message.
- Setting: grpc.max_receive_message_length (4 MB)

Fix, tested with 20,971,520:

```python
grpc.insecure_channel(target, options=[('grpc.max_receive_message_length', 50 * 1024 * 1024)])
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.
