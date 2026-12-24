# Ruby: default limits, tested

> Measured 2026-12-23 by running the program until it broke. No flags.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## JSON nesting

**100 levels** in version 4.0.10.
Past that: JSON::NestingError: nesting of 101 is too deep.

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: max_nesting (100)

Fix, tested with 500:

```ruby
JSON.parse(text, max_nesting: 1000)  # false means no limit
```

Before you use it: Deeper data needs more of the stack. Stay low for data that comes from outside.

## Recursion depth

**10,920 calls** in version 4.0.10.
Past that: SystemStackError: stack level too deep.

- Counted: Calls of a tiny function inside itself.

## JSON.generate nesting

**100 levels** in version 4.0.10.
Past that: JSON::NestingError: nesting of 100 is too deep. Did you try to serialize objects with circular references?

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: max_nesting (100)

Fix, tested with 500:

```ruby
JSON.generate(data, max_nesting: 1000)  # false means no limit
```

Before you use it: Deeper data needs more of the stack. Stay low for data that comes from outside.
