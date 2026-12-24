# ws (WebSocket library): default limits, tested

> Measured 2026-12-23 by running the program until it broke. WebSocketServer with no limits set.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest message the server accepts

**104,857,600 bytes** in version 8.23.4. (100 MB)
Past that: connection closed with code 1009.

- Counted: Bytes in one message.
- Setting: maxPayload (100 MB)

Fix, tested with 157,286,400:

```js
new WebSocketServer({ port: 8080, maxPayload: 500 * 1024 * 1024 })
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.
