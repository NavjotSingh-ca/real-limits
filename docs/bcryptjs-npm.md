# bcryptjs (npm): default limits, tested

> Measured 2026-12-24 by running the program until it broke. compareSync() against a hash of a longer password.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Password bytes that count

**72 bytes** in version 3.0.3.
Past that: No error. The rest of the password is ignored, so a different password also logs in. **This one is silent.**

- Counted: Bytes of the password that are actually checked.
- Note: Two passwords that share their first 72 bytes both log in. This matters if you add a long pepper in front, or use long passphrases. Emoji and accented letters take 2 to 4 bytes each.

Fix, tested with 200:

```js
import { createHash } from 'node:crypto';
bcrypt.hash(createHash('sha256').update(password).digest('base64'), 12)  // and the same for compare()
```

Before you use it: Passwords that are already saved were hashed without this step, so keep checking those the old way. For something new, Argon2id has no such limit.
