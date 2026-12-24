# Kubernetes: default limits, tested

> Measured 2026-12-23 by running the program until it broke. The API server with etcd, default flags. No cluster behind it: these limits are checked when an object is saved. Your provider may set others.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## ConfigMap size

**1,048,576 bytes** in version 1.38.0. (1 MB)
Past that: []: Too long: may not be more than 1048576 bytes.

- Counted: Bytes in all values together.
- Note: kubectl apply gives up much earlier, at about 262,000 bytes. See the limit for kubectl apply.

## Secret size

**1,048,576 bytes** in version 1.38.0. (1 MB)
Past that: data: Too long: may not be more than 1048576 bytes.

- Counted: Bytes in all values together, after base64 is decoded.

## All annotations on one object

**262,144 bytes** in version 1.38.0. (256 KB)
Past that: metadata.annotations: Too long: may not be more than 262144 bytes.

- Counted: Bytes in all names and values together.

## kubectl apply: ConfigMap size

**261,972 bytes** in version 1.38.0. (about 255.8 KB)
Past that: metadata.annotations: Too long: may not be more than 262144 bytes.

- Counted: Bytes in one value of a ConfigMap in a JSON file.
- Note: kubectl apply keeps a copy of the whole object in an annotation, and all annotations together may hold 262,144 bytes. Server-side apply does not need the copy. Large custom resource definitions fail for the same reason.

Fix, tested with 900,000:

```shell
kubectl apply --server-side -f file.yaml
```

Before you use it: If kubectl apply was used on the object before, it can report a conflict about who owns a field. Read it before you add --force-conflicts.

## Longest label value

**63 characters** in version 1.38.0.
Past that: metadata.labels: Invalid value: "aaa…": must be no more than 63 bytes.

- Counted: Characters.

## Longest label name

**63 characters** in version 1.38.0.
Past that: metadata.labels: Invalid value: "aaa…": name part must be no more than 63 bytes.

- Counted: Characters, without a prefix.

## Longest object name

**253 characters** in version 1.38.0.
Past that: metadata.name: Invalid value: "aaa…": must be no more than 253 characters.

- Counted: Characters in the name of a ConfigMap. Pods, Deployments and most other kinds use the same rule.

## Longest ConfigMap key

**253 characters** in version 1.38.0.
Past that: data[aaa…]: Invalid value: "aaa…": must be no more than 253 characters.

- Counted: Characters.

## Longest namespace name

**63 characters** in version 1.38.0.
Past that: [metadata.name: Invalid value: "aaa…": must be no more than 63 characters, metadata.labels: Invalid value: "aaa…": must be no more than 63 bytes].

- Counted: Characters.

## Longest Service name

**63 characters** in version 1.38.0.
Past that: metadata.name: Invalid value: "aaa…": must be no more than 63 characters.

- Counted: Characters.
- Note: Service names become part of a domain name, and one part of a domain name can have 63 characters.

## Longest container name

**63 characters** in version 1.38.0.
Past that: spec.containers[0].name: Invalid value: "aaa…": must be no more than 63 characters.

- Counted: Characters.

## Longest port name

**15 characters** in version 1.38.0.
Past that: spec.containers[0].ports[0].name: Invalid value: "aaaaaaaaaaaaaaaa": must be no more than 15 characters.

- Counted: Characters in the name of a container port.

## Longest pod hostname

**63 characters** in version 1.38.0.
Past that: spec.hostname: Invalid value: "aaa…": must be no more than 63 characters.

- Counted: Characters in spec.hostname.

## Longest CronJob name

**52 characters** in version 1.38.0.
Past that: metadata.name: Invalid value: "aaa…": must be no more than 52 characters.

- Counted: Characters.
- Note: Shorter than other names, because Kubernetes adds 11 characters for each job it starts.

## Highest NodePort

**32,767** in version 1.38.0.
Past that: spec.ports[0].nodePort: Invalid value: 32768: provided port is not in the valid range. The range of valid ports is 30000-32767.

- Counted: The port number. The range starts at 30,000.
- Setting: --service-node-port-range (30000-32767)

## Largest custom resource

**1,572,528 bytes** in version 1.38.0. (about 1.5 MB)
Past that: etcdserver: request is too large.

- Counted: Bytes in one value of a custom object. etcd sets this limit.
- Setting: etcd's --max-request-bytes (1.5 MB)
