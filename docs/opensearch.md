# OpenSearch: default limits, tested

> Measured 2026-12-23 by running the program until it broke. One node, no limits set. OpenSearch began as a copy of Elasticsearch and kept many of its defaults, but this is not a test of Elasticsearch.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest URL

**4,083 characters** in version 3.10.1.
Past that: too_long_http_line_exception: An HTTP line is larger than 4096 bytes.

- Counted: Characters after the host name: path and query together, in one GET request.
- Setting: http.max_initial_line_length (4kb)

## Longest regular expression in a query

**1,000 characters** in version 3.10.1.
Past that: illegal_argument_exception: The length of regex [1001] used in the Regexp Query request has exceeded the allowed maximum of [1000]. This maximum can be set by changing the [index.max_regex_length] index level setting.

- Counted: Characters in one regexp query.
- Setting: index.max_regex_length (1000)

Fix, tested with 4,000:

```json
PUT /my-index/_settings
{ "index.max_regex_length": 5000 }
```

Before you use it: One request can now use much more memory on every node.

## Longest index name

**255 bytes** in version 3.10.1.
Past that: invalid_index_name_exception: Invalid index name [aaa…], index name is too long, (256 > 255).

- Counted: Bytes.

## Fields in an index

**1,000 fields** in version 3.10.1.
Past that: illegal_argument_exception: Limit of total fields [1000] has been exceeded.

- Counted: Fields in the mapping of one index.
- Setting: index.mapping.total_fields.limit (1000)

Fix, tested with 4,000:

```json
PUT /my-index/_settings
{ "index.mapping.total_fields.limit": 5000 }
```

Before you use it: Every field costs memory on every node. Often it is better to turn off dynamic mapping.

## Nesting of fields

**20 levels** in version 3.10.1.
Past that: illegal_argument_exception: Limit of mapping depth [20] has been exceeded due to object field [a.a.a.a.a.a.a.a.a.a.a.a.a.a.a.a.a.a.a.a].

- Counted: Objects inside each other, the field itself included.
- Setting: index.mapping.depth.limit (20)

Fix, tested with 40:

```json
PUT /my-index/_settings
{ "index.mapping.depth.limit": 50 }
```

Before you use it: Deeper data needs more of the stack. Stay low for data that comes from outside.

## Nested fields in an index

**50 fields** in version 3.10.1.
Past that: illegal_argument_exception: Limit of nested fields [50] has been exceeded.

- Counted: Fields of the type nested.
- Setting: index.mapping.nested_fields.limit (50)

Fix, tested with 150:

```json
PUT /my-index/_settings
{ "index.mapping.nested_fields.limit": 200 }
```

Before you use it: Every field costs memory on every node. Often it is better to turn off dynamic mapping.

## Nested objects in a document

**10,000 objects** in version 3.10.1.
Past that: mapper_parsing_exception: The number of nested documents has exceeded the allowed limit of [10000]. This limit can be set by changing the [index.mapping.nested_objects.limit] index level setting.

- Counted: Objects in all nested fields together.
- Setting: index.mapping.nested_objects.limit (10000)

Fix, tested with 30,000:

```json
PUT /my-index/_settings
{ "index.mapping.nested_objects.limit": 50000 }
```

Before you use it: One request can now use much more memory on every node.

## Shards on one node

**1,000 shards** in version 3.10.1.
Past that: validation_exception: Validation Failed: 1: this action would add [1024] total LOCAL_ONLY shards, but this cluster currently has [0]/[1000] maximum LOCAL_ONLY shards open;.

- Counted: Primary shards of one new index, on an empty cluster with one node.
- Setting: cluster.max_shards_per_node (1000)
- Note: Replicas count too, and so do the shards of all other indexes.

## Longest keyword value

**32,766 bytes** in version 3.10.1. (32 KB)
Past that: max_bytes_length_exceeded_exception: bytes can be at most 32766 in length; got 32767.

- Counted: Bytes in one value of a keyword field.
- Note: The whole document is refused. Set ignore_above on the field to keep the document and skip the long value.

## Longest document id

**512 bytes** in version 3.10.1.
Past that: action_request_validation_exception: Validation Failed: 1: id [aaa…

- Counted: Bytes.

## Search results you can page through

**10,000 results** in version 3.10.1.
Past that: illegal_argument_exception: Result window is too large, from + size must be less than or equal to: [10000] but was [10001]. See the scroll api for a more efficient way to request large data sets. This limit can be set by changing the [inde…

- Counted: from and size together.
- Setting: index.max_result_window (10000)
- Note: To read further, use search_after or a scroll instead of a higher limit: every page keeps all results before it in memory.

Fix, tested with 40,000:

```json
PUT /my-index/_settings
{ "index.max_result_window": 50000 }
```

Before you use it: One request can now use much more memory on every node.

## Terms in a terms query

**65,536 terms** in version 3.10.1.
Past that: illegal_argument_exception: The number of terms [65537] used in the Terms Query request has exceeded the allowed maximum of [65536]. This maximum can be set by changing the [index.max_terms_count] index level setting.

- Counted: Values in one terms query.
- Setting: index.max_terms_count (65536)

Fix, tested with 150,000:

```json
PUT /my-index/_settings
{ "index.max_terms_count": 200000 }
```

Before you use it: One request can now use much more memory on every node.

## Clauses in a bool query

**1,024 clauses** in version 3.10.1.
Past that: too_many_clauses: maxClauseCount is set to 1024.

- Counted: Clauses in one should list.
- Setting: indices.query.bool.max_clause_count (1024)

Fix, tested with 4,000:

```json
PUT /_cluster/settings
{ "persistent": { "indices.query.bool.max_clause_count": 5000 } }
```

Before you use it: One request can now use much more memory on every node.

## Inner hits

**100 results** in version 3.10.1.
Past that: illegal_argument_exception: Inner result window is too large, the inner hit definition's [null]'s from + size must be less than or equal to: [100] but was [101]. This limit can be set by changing the [index.max_inner_result_window] index l…

- Counted: size in inner_hits.
- Setting: index.max_inner_result_window (100)

Fix, tested with 800:

```json
PUT /my-index/_settings
{ "index.max_inner_result_window": 1000 }
```

Before you use it: One request can now use much more memory on every node.

## Buckets in an aggregation

**65,535 buckets** in version 3.10.1.
Past that: too_many_buckets_exception: Trying to create too many buckets. Must be less than or equal to: [65535] but was [65536]. This limit can be set by changing the [search.max_buckets] cluster level setting.

- Counted: Buckets of one histogram.
- Setting: search.max_buckets (65535)

Fix, tested with 150,000:

```json
PUT /_cluster/settings
{ "persistent": { "search.max_buckets": 200000 } }
```

Before you use it: One request can now use much more memory on every node.

## Largest request

**104,857,600 bytes** in version 3.10.1. (100 MB)
Past that: HTTP 413.

- Counted: Bytes in one request body. Bulk requests count too.
- Setting: http.max_content_length (100mb)
