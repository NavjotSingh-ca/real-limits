**More honest about silent limits.** 70 limits fail without an error. We went over them again and found that for 13 of them a warning is still printed or logged somewhere. Each one now says where, in the new field `warning`.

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
