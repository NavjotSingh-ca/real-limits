# Postfix: default limits, tested

> Measured 2026-12-23 by running the program until it broke. Postfix's own defaults, not those of a distribution's main.cf. Every message was thrown away after it was accepted.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest email

**10,239,033 bytes** in version 3.8.6. (about 9.8 MB)
Past that: 552 5.3.4 Error: message file too big.

- Counted: Bytes of the message as sent, headers and encoded attachments included.
- Setting: message_size_limit (10240000)
- Note: Attachments grow by about a third when they are encoded for mail, so a file of about 7 MB is the most that fits. The exact number depends a little on the line lengths.

Fix, tested with 31,457,280:

```ini
message_size_limit = 50000000  # main.cf
```

Before you use it: Then run: postfix reload. Stay under mailbox_size_limit, which is 51,200,000 by default. Above it, Postfix stops delivering to mailboxes on the same computer.

## Connections at the same time

**100 connections** in version 3.8.6.
Past that: no greeting comes until another connection is closed.

- Counted: Open connections when a new one has to wait.
- Setting: default_process_limit (100)

## Recipients per message

**1,000 recipients** in version 3.8.6.
Past that: 452 4.5.3 Error: too many recipients.

- Counted: RCPT TO commands in one message.
- Setting: smtpd_recipient_limit (1000)

## Idle time before a connection is closed

**300 seconds** in version 3.8.6.
Past that: 421 4.4.2 localhost.example Error: timeout exceeded.

- Counted: Seconds a connection may sit unused after the greeting.
- Setting: smtpd_timeout (300s)
