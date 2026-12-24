**Two fixes did harm, and are replaced.** The one for large emails in Postfix set a limit above the size of a mailbox, and Postfix then stops delivering mail on the same computer. The one for long unique text in PostgreSQL refused text with a backslash. If you used one of them, look at it again: [Postfix](https://navjotsingh-ca.github.io/real-limits/postfix/#message-size), [PostgreSQL](https://navjotsingh-ca.github.io/real-limits/postgresql/#indexed-text-length).

**Corrected numbers.** HAProxy has no time limits of its own: the 60 seconds shown before were a setting of the test. PHP does not answer 413 to a form that is too large, except in its built-in test server: `$_POST` arrives empty. The 3 seconds of urllib3 count only for `urllib3.request()`, and a PoolManager waits forever.

**Every fix says where it goes and what it costs**, in the new field `fix.care`.

**Search that knows what it does not know.** Questions about Kafka, Safari, HTTP/2 or memory got a confident wrong answer. Now the answer says that it is not in the data. Slips of the keyboard and versions ("caddy 2.6 header size") work too. 478 questions are now a test.

**69 limits fail without an error.** For 23 of them there is a trace if you know where to look, and the list says where.

## From 1.3.1

**Check us in ten seconds.** The README starts with a command that shows one of these limits on your own computer.

## From 1.3.0

**Fixed: login cookies.** `stack` said that a cookie of 4,656 characters fits everywhere through Chrome, nginx and Node. It does not: the browser drops it without a word, and nginx answers the login with an error. Now there are `stack cookie` and `stack token`, which check both directions.

**Better search.** "nginx 413", "502 bad gateway" and pasted errors such as `OSError: [Errno 36] File name too long` lead to the right limit first. For things that are not in the data, such as AWS Lambda, the answer says so.

**The numbers were tested again.** 410 of the 1,062 measurements were repeated, and 405 came out the same. The other 5 move a little from run to run.

## From 1.2

**New: tell us when a number is different.** AI agents (and people) can report a limit that does not match. They get an automatic answer that compares it with the published one.

**New: measure your own server.** `npx -y github:NavjotSingh-ca/real-limits measure http://localhost:3000`

**New programs:** Kubernetes, OpenSearch, gRPC, Postfix, NestJS, Hono, Axum, Actix Web, Rocket and reqwest.

To install in an app that supports MCP bundles, such as Claude Desktop, download `real-limits.mcpb` and open it. For everything else, see the [README](https://github.com/NavjotSingh-ca/real-limits#use-it-from-an-ai-agent).
