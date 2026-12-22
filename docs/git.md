# Git: default limits, tested

> Measured 2026-12-21 by running the program until it broke. A new repository on ext4.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest branch name

**250 characters** in version 2.56.1.
Past that: fatal: cannot lock ref 'refs/heads/aaa…': Unable to create '…/repo2.56.1/.git/refs/heads/aaa….lock': File name too long.

- Counted: Characters without a slash. The file system's 255 minus Git's .lock.
- Versions: 2.56.1 (conda-forge): 250; 2.43.0 (Ubuntu 24.04 package): 250
