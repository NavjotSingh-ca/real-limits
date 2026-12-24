# RabbitMQ: default limits, tested

> Measured 2026-12-24 by running the program until it broke. No config file, one node, classic queues.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest message

**16,777,216 bytes** in version 4.4.2. (16 MB)
Past that: PRECONDITION_FAILED - message size 16777217 is larger than configured max size 16777216.

- Counted: Bytes in one message.
- Setting: max_message_size
- Versions: 4.4.2 (conda-forge): 16,777,216; 3.12.1 (Ubuntu 24.04 package): 134,217,728
- Note: Changed: 134,217,728 (128 MB) in version 3.12.1. Messages that worked before an upgrade can now fail.
- Elsewhere: [DevOps AI Toolkit](https://devopsaitoolkit.com/blog/rabbitmq-error-message-size-exceeds-limit/) says 128 MB "in modern versions" (out of date).
- Elsewhere: [CloudAMQP](https://www.cloudamqp.com/blog/what-is-the-message-size-limit-in-rabbitmq/) says 16 MB since 4.0, 128 MB before (matches).

Fix, tested with 52,428,800:

```ini
max_message_size = 134217728  # rabbitmq.conf
```

Before you use it: Each message is held in memory as a whole, so many large ones at once can fill it.

## Longest queue name

**255 bytes** in version 4.4.2.
Past that: It cannot be sent, because AMQP keeps the length in one byte. The client library raises an error.

- Counted: Bytes.
- Versions: 4.4.2 (conda-forge): 255; 3.12.1 (Ubuntu 24.04 package): 255

## Highest x-max-priority

**255** in version 4.4.2.
Past that: PRECONDITION_FAILED - invalid arg 'x-max-priority' for queue: {max_value_exceeded,256}.

- Counted: The value of x-max-priority.
- Versions: 4.4.2 (conda-forge): 255; 3.12.1 (Ubuntu 24.04 package): 255

## Channels per connection

**256 channels** in version 4.4.2.
Past that: NoFreeChannels: The connection has run out of free channels (host='localhost').

- Counted: Channels open at once on one connection.
- Setting: channel_max
- Versions: 4.4.2 (conda-forge): 256; 3.12.1 (Ubuntu 24.04 package): 2,047
- Note: Changed: 2,047 in version 3.12.1.

Fix, tested with 1,000:

```ini
channel_max = 2047  # rabbitmq.conf
```

Before you use it: Every channel costs memory. Often a few channels that stay open are enough.
