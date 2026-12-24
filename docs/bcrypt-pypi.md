# bcrypt (Python): default limits, tested

> Measured 2026-12-24 by running the program until it broke. hashpw() and checkpw().
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Password bytes that count

**72 bytes** in version 5.1.0.
Past that: ValueError: password cannot be longer than 72 bytes, truncate manually if necessary (e.g. my_password[:72]).

- Counted: Bytes of the password that are actually checked.
- Note: Version 5 raises an error. Older versions ignored the rest silently.

Fix, tested with 200:

```python
import base64, hashlib
ready = base64.b64encode(hashlib.sha256(password).digest())
bcrypt.hashpw(ready, bcrypt.gensalt())  # and the same before checkpw()
```

Before you use it: Passwords that are already saved were hashed without this step, so keep checking those the old way. For something new, Argon2id has no such limit.
