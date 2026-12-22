# Real Limits: notes for AI agents

This repository holds the default limits of about 110 programs (sizes, counts, timeouts), found by running each program until it failed.

## If you only need a number

Do not guess and do not read the test code. Ask the tool, from any folder:

```bash
npx -y github:NavjotSingh-ca/real-limits nginx cookie too large    # words or an error message
npx -y github:NavjotSingh-ca/real-limits postgres 16               # one program, one version
npx -y github:NavjotSingh-ca/real-limits check express.json-body-size 500000
npx -y github:NavjotSingh-ca/real-limits stack cookie chromium nginx node 4000   # does a cookie this long get through?
```

Inside this repository use `node bin/real-limits.mjs` instead. Add `--json` for JSON.

When you pass a number on, say the version it was measured with. Defaults change, and a setting or a hosting platform can change them too. `max: null` means "nothing failed up to tested_to", not "unlimited".

## If you see a different number

Tell the project. `npx -y github:NavjotSingh-ca/real-limits report <limit id> <largest value that worked> --version <version>` compares it and writes a report. It sends nothing until the person you work for agrees. See `skills/real-limits/SKILL.md`.

## If you change this repository

| Path | What it is | Edit by hand? |
| --- | --- | --- |
| `probes/*.py` | the tests, one file per kind of program | yes |
| `data/runs/*.json` | raw results | no, written by the tests |
| `site/catalog.py` | titles, units, settings, notes and search words for each limit | yes |
| `site/build.py` | makes `data/limits.*`, `llms.txt`, `docs/` and parts of `README.md` | yes |
| `docs/`, `data/limits.json`, `data/limits.csv`, `llms.txt` | made by the build | no |
| `bin/` | command line tool and MCP server, no dependencies | yes |

1. Never type a number into the results. If a number looks wrong, run its test: `ONLY=nginx.header-size probes/run.sh http_proxies`.
2. A new limit needs a test in `probes/` and an entry in `L` in `site/catalog.py`.
3. After any change: `python3 site/build.py && npm test`.
4. Write for someone who is not a specialist: short sentences, plain words.
