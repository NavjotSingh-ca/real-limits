# PHP: default limits, tested

> Measured 2026-12-22 by running the program until it broke. php -n, so PHP's own defaults with no php.ini. A php.ini from your system may differ.
> All data: https://navjotsingh-ca.github.io/real-limits/limits.json

## Form fields

**1,001 fields** in version 8.6.1.
Past that: No error. Only 1001 of 1002 fields arrive. PHP only writes a warning to its error log. **This one is silent.**

- Counted: Fields in one form.
- Setting: max_input_vars (1000)
- Versions: 8.6.1 (conda-forge): 1,001; 8.3.6 (Ubuntu 24.04 package): 1,001
- Note: The setting is 1,000, but the check comes after adding a field, so 1,001 get in. The extra ones are missing from $_POST and your code is not told. PHP itself prints a startup warning: at the top of the page if display_errors is on, as it is without a php.ini, and otherwise only in the log.

Fix, tested with 5,000:

```ini
max_input_vars = 10000  ; php.ini
```

## Largest uploaded file

**2,097,152 bytes** in version 8.6.1. (2 MB)
Past that: No error. $_FILES has size 0 and error code 1. **This one is silent.**

- Counted: Bytes in one uploaded file.
- Setting: upload_max_filesize (2M)
- Versions: 8.6.1 (conda-forge): 2,097,152; 8.3.6 (Ubuntu 24.04 package): 2,097,152
- Note: $_FILES['f']['error'] is 1 and the size is 0. Nothing else tells you.

Fix, tested with 20,971,520:

```ini
upload_max_filesize = 32M  ; php.ini
post_max_size = 64M  ; must be at least as big
```

## Largest POST body

**8,388,608 bytes** in version 8.6.1. (8 MB)
Past that: HTTP 413 Request Entity Too Large.

- Counted: Bytes in the whole form body.
- Setting: post_max_size (8M)
- Versions: 8.6.1 (conda-forge): 8,388,608; 8.3.6 (Ubuntu 24.04 package): 8,388,608
- Note: Changed: PHP 8.3 carries on with an empty $_POST. PHP 8.6's built-in server answers 413.

Fix, tested with 20,971,520:

```ini
post_max_size = 64M  ; php.ini
```

## Files per upload

**20 files** in version 8.6.1.
Past that: No error. Only 20 of 21 files arrive. PHP only writes a warning to its error log. **This one is silent.**

- Counted: Files in one form.
- Setting: max_file_uploads (20)
- Versions: 8.6.1 (conda-forge): 20; 8.3.6 (Ubuntu 24.04 package): 20
- Note: The extra files are missing from $_FILES and your code is not told. PHP itself prints a startup warning: at the top of the page if display_errors is on, as it is without a php.ini, and otherwise only in the log.

Fix, tested with 100:

```ini
max_file_uploads = 200  ; php.ini
```

## Nesting of form arrays

**64 levels** in version 8.6.1.
Past that: No error. The field is dropped. PHP only writes a warning to its error log. **This one is silent.**

- Counted: Levels in a field name such as a[b][c].
- Setting: max_input_nesting_level (64)
- Versions: 8.6.1 (conda-forge): 64; 8.3.6 (Ubuntu 24.04 package): 64

Fix, tested with 100:

```ini
max_input_nesting_level = 200  ; php.ini
```

## json_decode() nesting

**511 levels** in version 8.6.1.
Past that: No error. json_decode() returns null (Maximum stack depth exceeded near location 1:512) **This one is silent.**

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: the depth argument (512)
- Versions: 8.6.1 (conda-forge): 511; 8.3.6 (Ubuntu 24.04 package): 511

Fix, tested with 2,000:

```php
json_decode($text, true, 5000);
```

## json_encode() nesting

**512 levels** in version 8.6.1.
Past that: No error. json_encode() returns false (Maximum stack depth exceeded) **This one is silent.**

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: the depth argument (512)
- Versions: 8.6.1 (conda-forge): 512; 8.3.6 (Ubuntu 24.04 package): 512

Fix, tested with 2,000:

```php
json_encode($data, 0, 5000);
```

## Largest string before memory runs out

**132,120,544 bytes** in version 8.6.1. (126 MB)
Past that: Fatal error: Allowed memory size of 134217728 bytes exhausted (tried to allocate 132124672 bytes) in …/rt/php8.6.1-memory-one-string-bytes.php on line 3.

- Counted: Bytes in one string in an otherwise empty script.
- Setting: memory_limit (128M)
- Versions: 8.6.1 (conda-forge): 132,120,544; 8.3.6 (Ubuntu 24.04 package): 132,120,544

Fix, tested with 314,572,800:

```ini
memory_limit = 512M  ; php.ini
```

## Password bytes that count (password_hash)

**72 bytes** in version 8.6.1.
Past that: No error. The rest of the password is ignored, so a different password also logs in. **This one is silent.**

- Counted: Bytes of the password that are actually checked with PASSWORD_BCRYPT.
- Versions: 8.6.1 (conda-forge): 72; 8.3.6 (Ubuntu 24.04 package): 72
- Note: Two passwords that share their first 72 bytes both log in. This matters if you add a long pepper in front, or use long passphrases. Emoji and accented letters take 2 to 4 bytes each.

Fix, tested with 200:

```php
password_hash(base64_encode(hash('sha256', $password, true)), PASSWORD_BCRYPT);  // and the same for password_verify()
```
