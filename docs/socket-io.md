# Socket.IO: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Default server, WebSocket transport.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest message the server accepts

**999,990 characters** in version 4.8.4. (about 976.6 KB)
Past that: disconnected: transport close.

- Counted: Characters of text in one event with a 1 letter name.
- Setting: maxHttpBufferSize (1e6)

Fix, tested with 5,000,000:

```js
const io = new Server(server, { maxHttpBufferSize: 1e8 });
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.
