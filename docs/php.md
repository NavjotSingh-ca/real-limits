# PHP: default limits, tested

> Measured 2026-12-24 by running the program until it broke. php -n, so PHP's own defaults with no php.ini, through its built-in server. A php.ini from your system may differ.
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

Before you use it: PHP-FPM needs a restart afterwards. More parts mean more work per request, which can be used to keep a server busy. Raise it only as far as you need.

## Largest uploaded file

**2,097,152 bytes** in version 8.6.1. (2 MB)
Past that: No error. The file is gone, and $_FILES has size 0. Only $_FILES['f']['error'] says so: it is 1. **This one is silent.**

- Counted: Bytes in one uploaded file.
- Setting: upload_max_filesize (2M)
- Versions: 8.6.1 (conda-forge): 2,097,152; 8.3.6 (Ubuntu 24.04 package): 2,097,152
- Note: Always check $_FILES['f']['error'] before you use an upload: 0 means it arrived whole.

Fix, tested with 20,971,520:

```ini
upload_max_filesize = 32M  ; php.ini
post_max_size = 64M  ; must be at least as big
```

Before you use it: PHP-FPM needs a restart afterwards. The web server in front has its own limit, 1 MB in nginx.

## Largest POST body

**8,388,608 bytes** in version 8.6.1. (8 MB)
Past that: No error. $_POST and $_FILES arrive empty and your page runs as usual. PHP only writes a warning to its error log. **This one is silent.**

- Counted: Bytes in the whole form body.
- Setting: post_max_size (8M)
- Versions: 8.6.1 (conda-forge): 8,388,608; 8.3.6 (Ubuntu 24.04 package): 8,388,608
- Note: Checked with PHP 8.6's CGI program too, which reads php.ini and forms like PHP-FPM does. Only the built-in test server (php -S) of PHP 8.6 answers 413 instead.

Fix, tested with 20,971,520:

```ini
post_max_size = 64M  ; php.ini
```

Before you use it: PHP-FPM needs a restart afterwards. The web server in front has its own limit, 1 MB in nginx.

## Files in one form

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

Before you use it: PHP-FPM needs a restart afterwards. All files together still have to fit in post_max_size.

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

Before you use it: PHP-FPM needs a restart afterwards. Deeper data needs more of the stack. Stay low for data that comes from outside.

## json_decode() nesting

**511 levels** in version 8.6.1.
Past that: No error. json_decode() returns null (Maximum stack depth exceeded near location 1:512). Only json_last_error_msg() has the reason. **This one is silent.**

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: the depth argument (512)
- Versions: 8.6.1 (conda-forge): 511; 8.3.6 (Ubuntu 24.04 package): 511

Fix, tested with 2,000:

```php
json_decode($text, true, 5000);
```

Before you use it: Deeper data needs more of the stack. Stay low for data that comes from outside.

## json_encode() nesting

**512 levels** in version 8.6.1.
Past that: No error. json_encode() returns false (Maximum stack depth exceeded). Only json_last_error_msg() has the reason. **This one is silent.**

- Counted: Arrays inside each other, with one number in the innermost.
- Setting: the depth argument (512)
- Versions: 8.6.1 (conda-forge): 512; 8.3.6 (Ubuntu 24.04 package): 512

Fix, tested with 2,000:

```php
json_encode($data, 0, 5000);
```

Before you use it: Deeper data needs more of the stack. Stay low for data that comes from outside.

## Largest string before memory runs out

**132,120,544 bytes** in version 8.6.1. (126 MB)
Past that: Fatal error: Allowed memory size of 134217728 bytes exhausted.

- Counted: Bytes in one string in an otherwise empty script.
- Setting: memory_limit (128M)
- Versions: 8.6.1 (conda-forge): 132,120,544; 8.3.6 (Ubuntu 24.04 package): 132,120,544
- Note: On the command line, Ubuntu and Debian set no limit at all.

Fix, tested with 314,572,800:

```ini
memory_limit = 512M  ; php.ini
```

Before you use it: Every PHP process may now use this much. With 50 of them that can be 25 GB.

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

Before you use it: Passwords that are already saved were hashed without this step, so keep checking those the old way. For something new, Argon2id has no such limit.
