# gRPC in Node.js (@grpc/grpc-js): default limits, tested

> Measured 2026-12-23 by running the program until it broke. new Server() and new Client(). The other side had its own limit switched off.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest metadata

**104,857 characters** in version 1.14.7. (about 102.4 KB)
Past that: INTERNAL: Received RST_STREAM with code 9.

- Counted: Characters in one metadata value sent to a server.

## Largest message a server accepts

**4,194,304 bytes** in version 1.14.7. (4 MB)
Past that: RESOURCE_EXHAUSTED: Received message larger than max (4194305 vs 4194304).

- Counted: Bytes in one message.
- Setting: grpc.max_receive_message_length (4 MB)

Fix, tested with 20,971,520:

```js
new grpc.Server({ 'grpc.max_receive_message_length': 50 * 1024 * 1024 })
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.

## Largest message a client accepts

**4,194,304 bytes** in version 1.14.7. (4 MB)
Past that: RESOURCE_EXHAUSTED: Received message larger than max (4194305 vs 4194304).

- Counted: Bytes in one message.
- Setting: grpc.max_receive_message_length (4 MB)

Fix, tested with 20,971,520:

```js
new Client(address, credentials, { 'grpc.max_receive_message_length': 50 * 1024 * 1024 })
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.
