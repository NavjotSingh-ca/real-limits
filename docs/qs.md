# qs (query string parser): default limits, tested

> Measured 2026-12-23 by running the program until it broke. qs.parse() with no options. Express uses it for extended forms.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Items in an array

**20 items** in version 6.17.2.
Past that: No error. The array becomes an object with numbered keys. **This one is silent.**

- Counted: a[]=1&a[]=2… items that still arrive as an array.
- Setting: arrayLimit (20)
- Note: The 21st item turns the whole array into an object with keys "0", "1", "2"…, so .map() and .length break.

Fix, tested with 500:

```js
qs.parse(text, { arrayLimit: 1000 })
```

Before you use it: More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Highest array index

**19** in version 6.17.2.
Past that: No error. The array becomes an object. **This one is silent.**

- Counted: The number in a[N]=x that still gives an array.
- Setting: arrayLimit (20)

Fix, tested with 500:

```js
qs.parse(text, { arrayLimit: 1000 })
```

Before you use it: One short address can now make an array of 1,000 items. Raise it only as far as you need.

## Parameters

**1,000 parameters** in version 6.17.2.
Past that: No error. Only 1000 of 1001 were read. **This one is silent.**

- Counted: Parameters in one query string.
- Setting: parameterLimit (1000)

Fix, tested with 5,000:

```js
qs.parse(text, { parameterLimit: 10000 })
```

Before you use it: More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Nesting of objects

**5 levels** in version 6.17.2.
Past that: No error. Only 5 levels were read, the rest is kept as one odd key. **This one is silent.**

- Counted: Levels in a[b][c]… below the first name.
- Setting: depth (5)

Fix, tested with 15:

```js
qs.parse(text, { depth: 20 })
```

Before you use it: Deeper data needs more of the stack. Stay low for data that comes from outside.
