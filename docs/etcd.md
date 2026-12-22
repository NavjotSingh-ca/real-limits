# etcd: default limits, tested

> Measured 2026-12-22 by running the program until it broke. One node, default flags.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest value

**1,572,839 bytes** in version 3.7.5. (about 1.5 MB)
Past that: etcdserver: request is too large.

- Counted: Bytes in one value, with a 1 letter key.
- Setting: --max-request-bytes (1572864)
- Versions: 3.7.5 (conda-forge): 1,572,839; 3.4.30 (Ubuntu 24.04 package): 1,572,839
- Note: It moves by one byte between starts of the server. Measured twice: 1,572,839 and 1,572,840. The lower one is shown.

Fix, tested with 5,242,880:

```sh
etcd --max-request-bytes 10485760
```

## Operations in a transaction

**128 operations** in version 3.7.5.
Past that: etcdserver: too many operations in txn request.

- Counted: Puts in one transaction.
- Setting: --max-txn-ops (128)
- Versions: 3.7.5 (conda-forge): 128; 3.4.30 (Ubuntu 24.04 package): 128

Fix, tested with 500:

```sh
etcd --max-txn-ops 1000
```
