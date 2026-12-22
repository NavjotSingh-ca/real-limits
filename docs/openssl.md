# OpenSSL: default limits, tested

> Measured 2026-12-21 by running the program until it broke. openssl req -x509.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Certificate common name (CN)

**64 characters** in version 3.0.13.
Past that: error:06800097:asn1 encoding routines:ASN1_mbstring_ncopy:string too long: maxsize=64.

- Counted: Characters.
- Note: Put long names in the subject alternative name (SAN) instead.
