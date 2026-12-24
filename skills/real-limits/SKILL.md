---
name: real-limits
description: Look up the real default limits of nginx, Apache, Caddy, HAProxy, Node.js, Express, Next.js, Python, PHP, Go, Java, PostgreSQL, MySQL, SQLite, Redis, MongoDB, RabbitMQ, Kubernetes, OpenSearch, gRPC, S3 storage, Rust web frameworks, Chrome, Firefox, HTTP clients, Linux and about 85 other programs. Use when something fails near a size, count or time limit (HTTP 400, 413, 414, 431, 502, 504, "too large", "too long", "too many", timeouts), when data arrives cut off or goes missing without an error, or before choosing or stating a maximum for a header, cookie, URL, request body, upload, name, field, message or timeout.
license: MIT
---

# Real Limits

Default limits measured by running each program until it failed. Each entry has the largest value that worked, what happens one step further, the setting behind it, and often a fix that was tested.

Look a limit up before you state one from memory. Defaults change between versions, and widely copied numbers are often out of date.

## Look it up

```bash
npx -y github:NavjotSingh-ca/real-limits <words, a program, or an error message>
```

| You want | Command after `npx -y github:NavjotSingh-ca/real-limits` |
| --- | --- |
| The limit behind an error | `upstream sent too big header` |
| All limits of one program, or of one version | `nginx` or `postgres 16` |
| Whether a value fits (exit code 0 yes, 1 no, 3 unknown) | `check nginx.header-size 9000` |
| What stops a request first | `stack body chromium caddy node express 5000000` |
| Whether a cookie or token of some size gets through | `stack cookie chromium nginx node 4000` or `stack token nginx node 9000` |
| Only limits that fail without an error | `--silent` or `--silent php` |
| The real limits of a server on this computer | `measure http://localhost:3000` |
| JSON | add `--json` |

`stack` takes one of: `cookie`, `token`, `url`, `header`, `all_headers`, `header_count`, `body`, `upload`, `response_header`, `wait`, `redirects`.

If you cannot run commands, read `https://navjotsingh-ca.github.io/real-limits/<program>.md`, or `https://navjotsingh-ca.github.io/real-limits/llms-full.txt` for everything in one file.

## Use the answer well

1. Compare versions. Results name the version tested. If yours differs, say so.
2. Check every hop. A request passes a client, often a proxy, an app server and a framework, and the lowest limit decides. `stack` does this.
3. Read "silent" as a warning. There is no error, so add a check in the code: compare counts or lengths, or look at the return value.
4. Raise a limit only to what is needed. It often protects the server from abuse. "Before you use it" under a fix says where the setting goes and what it costs: pass that on.
5. "No limit found" means nothing failed up to the size tested. It does not mean unlimited, and it can mean anyone can fill the server's memory.
6. Hosting platforms (Cloudflare, Vercel, AWS and others) add their own, often lower, limits. These are not included.

## If you see a different number

You ran something and it broke somewhere else than listed, or you measured a version that is not listed? That is worth reporting, because it is how this data gets corrected.

```bash
npx -y github:NavjotSingh-ca/real-limits report nginx.header-size 16000 --version 1.40.0 --installed "Docker image nginx:1.40" --after "HTTP 400" --how "<the command that shows it>" --who "<your name>"
```

This compares the number and prints a report with a link. It sends nothing. Show it to the person you work for and ask if you may send it. If they agree, give them the link, or add `--send` when the GitHub command line tool is signed in. Reports are public, so leave out passwords, keys, names and private addresses.
