# Django: default limits, tested

> Measured 2026-12-21 by running the program until it broke. Served by Waitress. No upload settings changed.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest request body, without files

**2,621,440 bytes** in version 6.1.4. (about 2.5 MB)
Past that: HTTP 400 Bad Request (400)

- Counted: Bytes in the whole body when you read request.body.
- Setting: DATA_UPLOAD_MAX_MEMORY_SIZE (2621440)

Fix, tested with 5,242,880:

```python
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # settings.py
```

## Form fields

**1,000 fields** in version 6.1.4.
Past that: HTTP 400 Bad Request (400)

- Counted: Fields in one form.
- Setting: DATA_UPLOAD_MAX_NUMBER_FIELDS (1000)

Fix, tested with 5,000:

```python
DATA_UPLOAD_MAX_NUMBER_FIELDS = 10000  # settings.py
```

## Files per upload

**100 files** in version 6.1.4.
Past that: HTTP 400 Bad Request (400)

- Counted: Files in one multipart form.
- Setting: DATA_UPLOAD_MAX_NUMBER_FILES (100)

Fix, tested with 500:

```python
DATA_UPLOAD_MAX_NUMBER_FILES = 1000  # settings.py
```
