# FastAPI / Starlette: default limits, tested

> Measured 2026-12-24 by running the program until it broke. Served by Uvicorn. request.form() with no arguments.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Largest JSON body

**No limit found up to 134,217,728 bytes** in version 0.168.4.

- Counted: Bytes in the whole JSON body.
- Note: There is no limit, so anyone can send a huge body. Set one in the proxy in front.

## Form fields

**1,000 fields** in version 0.168.4.
Past that: HTTP 400 {"detail":"Too many fields. Maximum number of fields is 1000."}.

- Counted: Fields in one form.
- Setting: max_fields (1000)

Fix, tested with 5,000:

```python
form = await request.form(max_fields=10000)
```

Before you use it: This works when you call request.form() yourself. With Form() and File() parameters, use FastAPI(form_limits={...}), which the version tested here has. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Files in one form

**1,000 files** in version 0.168.4.
Past that: HTTP 400 {"detail":"Too many files. Maximum number of files is 1000."}.

- Counted: Files in one multipart form.
- Setting: max_files (1000)

Fix, tested with 3,000:

```python
form = await request.form(max_files=10000)
```

Before you use it: This works when you call request.form() yourself. With Form() and File() parameters, use FastAPI(form_limits={...}), which the version tested here has. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest text field in a multipart form

**1,048,576 bytes** in version 0.168.4. (1 MB)
Past that: HTTP 400 {"detail":"Part exceeded maximum size of 1024KB."}.

- Counted: Bytes in one non-file field.
- Setting: max_part_size (1 MB)

Fix, tested with 5,242,880:

```python
form = await request.form(max_part_size=10 * 1024 * 1024)
```

Before you use it: This works when you call request.form() yourself. With Form() and File() parameters, use FastAPI(form_limits={...}), which the version tested here has. The whole body is read into memory, so anyone who can send a request can fill it. Use it only on the routes that need it, if you can.
