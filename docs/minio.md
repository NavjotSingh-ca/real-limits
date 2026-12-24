# MinIO (S3 API): default limits, tested

> Measured 2026-12-24 by running the program until it broke. One node, default settings. MinIO follows Amazon S3's documented limits, but this is not a test of Amazon S3.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Longest object key

**1,024 bytes** in version 2025-10-15.
Past that: KeyTooLongError: Your key is too long.

- Counted: Bytes.

## Longest bucket name

**63 characters** in version 2025-10-15.
Past that: InvalidBucketName: The specified bucket is not valid.

- Counted: Characters.

## User metadata on an object

**2,037 characters** in version 2025-10-15.
Past that: MetadataTooLarge: Your metadata headers exceed the maximum allowed metadata size.

- Counted: Characters in one metadata value with a 1 letter name.

## Tags on an object

**10 tags** in version 2025-10-15.
Past that: BadRequest: Tags cannot be more than 10.

- Counted: Tags.

## Longest tag name

**128 characters** in version 2025-10-15.
Past that: InvalidTag: The TagKey you have provided is invalid.

- Counted: Characters.

## Longest tag value

**256 characters** in version 2025-10-15.
Past that: InvalidTag: The TagValue you have provided is invalid.

- Counted: Characters.

## Parts in a multipart upload

**10,000 parts** in version 2025-10-15.
Past that: InvalidArgument: Part number must be an integer between 1 and 10000, inclusive.

- Counted: The highest part number.
- Note: The same number Amazon documents for S3.

## Objects in one DeleteObjects call

**1,000 objects** in version 2025-10-15.
Past that: MalformedXML: The XML you provided was not well-formed or did not validate against our published schema.

- Counted: Keys in one request.

## Lifetime of a presigned URL

**604,800 seconds** in version 2025-10-15. (7 days)
Past that: AuthorizationQueryParametersError: X-Amz-Expires must be less than a week (in seconds); that is, the given X-Amz-Expires must be less than 604800 seconds.

- Counted: Seconds. The limit is 7 days.

## Objects in one listing page

**1,000 objects** in version 2025-10-15.
Past that: No error. The page has only 1000. IsTruncated is true in the answer. **This one is silent.**

- Counted: Objects returned by one ListObjectsV2 call.
