# Real Limits

**How much software takes before it breaks.** We ran <!--programs-->112<!--/--> programs until they did, and wrote down the exact number, what happens one step past it, and a fix that we tested.

**[Search the limits](https://navjotsingh-ca.github.io/real-limits/)**, [connect your AI agent](#use-it-from-an-ai-agent), or [get all the data](data/limits.json).

Every server, browser and database has limits you only meet when something fails: a login cookie gets too big, a list gets cut off, a message disappears. Guides often copy these numbers from each other, or from versions that are long gone. Here they come from running the real thing.

## See one for yourself

You need Node.js and ten seconds. Paste this into a terminal on Mac or Linux:

```bash
cd "$(mktemp -d)" && npm install --silent bcrypt && node -e '
const bcrypt = require("bcrypt");
const saved = bcrypt.hashSync("a".repeat(72) + "my secret", 10);
console.log("Wrong password accepted:", bcrypt.compareSync("a".repeat(72) + "WRONG", saved));'
```

It prints `Wrong password accepted: true`. bcrypt reads only the first 72 bytes of a password and says nothing about the rest.

## Some that say nothing when they fail

<!--silent-->
| Program | Limit | One step further |
| --- | --- | --- |
| bcrypt (npm) | Password bytes that count: **72 bytes** | The rest of the password is ignored, so a different password also logs in. |
| Chromium | Cookies per site: **180 cookies** | Only 150 of 181 cookies were kept. |
| qs (query string parser) | Items in an array: **20 items** | The array becomes an object with numbered keys. |
| Memcached | Longest expiry time in seconds: **2,592,000 seconds** | Answers STORED, but the item is already gone when you read it. |
| Node.js | Largest whole number in JSON: **9,007,199,254,740,992** | 9007199254740993 becomes 9007199254740992. |
| PHP | Password bytes that count (password_hash): **72 bytes** | The rest of the password is ignored, so a different password also logs in. |
| qs (query string parser) | Nesting of objects: **5 levels** | Only 5 levels were read, the rest is kept as one odd key. |
| Bash | Exit code: **255** | exit 256 becomes exit code 0. |
| Linux | Line typed or pasted into a terminal: **4,095 characters** | The program receives only 4095 characters. |
<!--/-->

There are <!--silentcount-->69<!--/--> limits like these that [fail without an error](https://navjotsingh-ca.github.io/real-limits/silent/). For <!--warned-->23<!--/--> of them there is a trace if you know where to look, such as a line in a log or a value your code can ask for, and the list says where. The ones above leave none.

## Use it from an AI agent

Your agent can look limits up itself, offline, with this MCP server. It needs Node.js 18 or newer and nothing else.

**Claude Code**

```bash
claude mcp add real-limits -- npx -y github:NavjotSingh-ca/real-limits mcp
```

Or as a plugin, which adds the skill too: `/plugin install real-limits --marketplace NavjotSingh-ca/real-limits`

**Claude Desktop**: download `real-limits.mcpb` from the [latest release](https://github.com/NavjotSingh-ca/real-limits/releases/latest) and open it.

**Cursor, Windsurf, and most others** (in their MCP settings file)

```json
{
  "mcpServers": {
    "real-limits": { "command": "npx", "args": ["-y", "github:NavjotSingh-ca/real-limits", "mcp"] }
  }
}
```

**VS Code** (`.vscode/mcp.json`)

```json
{
  "servers": {
    "real-limits": { "type": "stdio", "command": "npx", "args": ["-y", "github:NavjotSingh-ca/real-limits", "mcp"] }
  }
}
```

It is also in the official [MCP Registry](https://registry.modelcontextprotocol.io/?q=real-limits) as `io.github.NavjotSingh-ca/real-limits`.

It has seven tools:

| Tool | What it answers |
| --- | --- |
| `search_limits` | "nginx cookie too large", or a pasted error message |
| `check_value` | Does 9,000 fit in nginx's header limit? If not, how do I raise it? |
| `check_stack` | 5 MB of JSON goes through Chrome, Caddy, Node and Express. Which one stops it? Does a cookie of 4,000 characters get through? |
| `list_program_limits` | Everything about PostgreSQL 16 |
| `list_programs` | What was measured |
| `measure_server` | What does the server on my own computer really accept? |
| `report_difference` | "I ran it and got another number": writes a report, so the data gets better |

**As a skill**, if your agent uses [Agent Skills](https://agentskills.io): copy [`skills/real-limits`](skills/real-limits) or run `npx skills add NavjotSingh-ca/real-limits`.

**Without installing anything**, give your agent one of these:

- [`llms.txt`](https://navjotsingh-ca.github.io/real-limits/llms.txt): the overview
- [`llms-full.txt`](https://navjotsingh-ca.github.io/real-limits/llms-full.txt): every limit, one line each
- `https://navjotsingh-ca.github.io/real-limits/api/nginx.json` or `/nginx.md`: one program

## Use it from the command line

```bash
npx -y github:NavjotSingh-ca/real-limits cookie too large
npx -y github:NavjotSingh-ca/real-limits postgres 16
npx -y github:NavjotSingh-ca/real-limits stack header chromium caddy node
npx -y github:NavjotSingh-ca/real-limits stack cookie chromium nginx node 4000   # does a login cookie of this size get through?
npx -y github:NavjotSingh-ca/real-limits check nginx.header-size 9000   # exit code 1: does not fit
```

### Will this cookie or token get through?

Login tokens grow, for example when their signatures become [quantum-safe](https://github.com/NavjotSingh-ca/quantum-crash-test). Two things surprise people:

- A browser drops a cookie of more than 4,096 characters without an error.
- A cookie also has to fit in the answer that sets it. nginx, with its defaults, answers 502 there at about 4,000 characters, long before its limit for requests (about 8,000). Splitting the cookie does not help against that.

`stack cookie` checks both ways, for any programs you name. `stack token` does the same for a token in the `Authorization` header.

### Measure your own server

```bash
npx -y github:NavjotSingh-ca/real-limits measure http://localhost:3000
```

It finds the longest URL, largest header, number of headers and largest body that your server accepts, and compares them with the published defaults. It only works on `localhost`, unless you say the server is yours.

## When a number is different

Defaults change, so agents are asked to speak up when they see something else. `report_difference` (or `real-limits report`) compares the number and writes the report. **It never sends anything by itself:** the agent shows it to you, and you decide. One tap opens it on GitHub, filled in.

Every report gets an automatic answer within a minute: does it match, is it a different version, did others see the same? A report never changes the published data directly, because then anyone could make agents repeat a wrong number. It is measured again first.

You can also [fill in the form yourself](https://github.com/NavjotSingh-ca/real-limits/issues/new?template=report.yml).

## What the data looks like

[`data/limits.json`](data/limits.json) has one object per limit ([schema](data/limits.schema.json)). There is also a [CSV](data/limits.csv).

<!--example-->
```json
{
  "id": "nginx.header-size",
  "title": "Largest single request header",
  "counts": "Characters in one header's value (a cookie or token, for example). The whole request had only the usual few headers besides this.",
  "unit": "characters",
  "version": "1.31.11",
  "max": 8182,
  "silent": false,
  "what_happens": "HTTP 400 Request Header Or Cookie Too Large.",
  "setting": "large_client_header_buffers (4 8k)",
  "fix": {
    "code": "large_client_header_buffers 8 256k;",
    "language": "nginx",
    "tested_with": 60000,
    "care": "In nginx.conf, inside http { }. When several sites share an address, nginx can use the value of the default one. Every request may now use up to this much memory, so raise it only as far as you need."
  },
  "url": "https://navjotsingh-ca.github.io/real-limits/nginx/#header-size"
}
```
<!--/-->

`max` is the largest value that worked. `max: null` means nothing failed up to `tested_to`, not that there is no limit. `silent: true` means there was no error. `fix.care` says where the setting goes, and what raising it costs.

## How it is measured

1. Start the program with its default settings.
2. Send something twice as big each time until it fails, then narrow it down to the exact edge.
3. Check the edge again: the last good value must work and the next one must fail, every time. If the edge moves, use the largest value that worked 8 times out of 8.
4. Look further past the edge too, because some programs fail in a different way there.
5. For the fixes: start the program again with the changed setting, and check that a much larger value now works.

For web servers, the requests were sent twice: in one go, and in small pieces like on a slow connection. Where that changed the number, the lower one is published.

Then everything was measured a second time: of <!--twice-->994<!--/--> numbers, <!--same-->975<!--/--> came out the same. The other <!--different-->19<!--/--> move a little from run to run, because of timing, free memory or how the program started. For those the lower value is shown. Both runs are in [`data/runs`](data/runs) and [`data/first-run`](data/first-run).

Two more checks, so that you don't have to take our word for it:

- **On another computer, in public.** GitHub's own computers install every program from scratch and run every test. Of <!--public-->928<!--/--> numbers for the same versions, <!--publicsame-->919<!--/--> came out the same. The others differ by a few bytes, or depend on timing or free memory. [The runs](https://github.com/NavjotSingh-ca/real-limits/actions/workflows/measure.yml) are open (GitHub keeps their logs for 90 days), and so are [the results](data/github-run).
- **With other code.** [`bin/measure.js`](bin/measure.js), written separately in another language, measured 40 web servers again. 185 of 200 numbers were identical. The other 15 are limits that depend on how the data arrives, that differ between a long path and a long query, or that fail silently and can't be seen from outside. The notes on those limits say so.

**It is measured again every month.** GitHub does all of this with the newest version of every program, measures everything that changed a second time, and lists it in one issue. Nothing is published before a person has looked at it.

## Know before you rely on it

- **These are defaults of one build on one machine** (Linux, x86-64). Ubuntu packages carry extra patches, and some limits are chosen when a program is compiled. Every number says which version and package it came from.
- **Your hosting may be stricter.** Cloudflare, Vercel, AWS and others have limits of their own. They are not in here.
- **A limit is often there to protect you.** Raising it lets others send you more. Raise it to what you need, not to the maximum.
- **"No limit found" is not "safe".** It can mean that anyone can fill up your memory.
- Recursion depth, spread arguments and similar limits depend on how much memory is free at that moment. Treat them as rough.
- This was built and tested with Claude, an AI, and has not been reviewed by a second person. The tests are all here, and they run in public, so you can check any number yourself.

## Check a number yourself

In a throwaway Ubuntu 24.04 container, as root:

```bash
probes/setup.sh                                   # installs about 110 programs, needs about 30 GB
ONLY=nginx.header-size probes/run.sh http_proxies # or probes/run.sh for everything
python3 site/build.py                             # rebuilds the data files and the website
```

Want a program added? [Open an issue](https://github.com/NavjotSingh-ca/real-limits/issues/new/choose). [CONTRIBUTING.md](CONTRIBUTING.md) shows how to add a test.

## Related

- [awesome-limits](https://github.com/lorin/awesome-limits): times when a limit took a big service down
- [proxyprober](https://github.com/Lekensteyn/proxyprober) and [upload-limit-check](https://github.com/saizul/upload-limit-check): find the limits of your own live site
- The website uses [Overpass](https://github.com/RedHatOfficial/Overpass), a typeface based on North American road signs (SIL Open Font License)

## Works well with

Four tools for AI agents, for four different moments. Each works alone.

| Tool | When | What it does |
| --- | --- | --- |
| [homebound](https://github.com/NavjotSingh-ca/homebound) | before a command runs | It says no if the command would change files outside your project. |
| [Said OK](https://github.com/NavjotSingh-ca/said-ok) | after a command said OK | It knows which commands say OK when the job was not done, and what to check. |
| [Halfway](https://github.com/NavjotSingh-ca/halfway) | after a command was killed | It says what is left behind, and which cleanup was tested. |

In Claude Code you get them from the same list:

```
claude plugin install homebound@real-limits
claude plugin install said-ok@real-limits
claude plugin install halfway@real-limits
```

## License

The data is [CC0](data/LICENSE): use it for anything, no credit needed. The code is [MIT](LICENSE).
