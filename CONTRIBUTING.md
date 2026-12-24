# Contributing

**A number is wrong?** Open an issue with the program, its version, how you installed it, and what you saw. A command that shows it is best.

**Want a new limit or program?** A test is a function that takes a number and either returns or raises `Fail`. The engine finds the edge:

```python
from core import Fail, Recorder

rec = Recorder("system")

def probe(n):
    if not works_with(n):
        raise Fail("the error message people see")            # it failed, and said so
    if came_back_shorter(n):
        raise Fail("no error: the name was cut", "silent")    # it failed, and said nothing

rec.measure("program.limit-name", version, source, probe, start=1, ceiling=1 << 20)
rec.save()
```

Then:

1. Add the limit to `L` in `site/catalog.py`: its title, exactly what is counted, the unit, and words people would search for.
2. Run `python3 site/build.py && npm test`.

**The monthly run.** On the 3rd of every month, [`measure.yml`](.github/workflows/measure.yml) measures everything with the newest versions. It writes to one branch (`measured/latest`) and one issue, and replaces both the next month. The published numbers name their version and stay right, so nothing has to be done. To add the new versions, follow the steps in the issue. GitHub switches monthly runs off after 60 days without any activity in the repository; "Enable workflow" on [its page](https://github.com/NavjotSingh-ca/real-limits/actions/workflows/measure.yml) switches it on again.

Rules that keep the numbers worth trusting:

- Test the default setup. If a program cannot run without a setting, say so in its description.
- Count one clear thing, and write down what it includes.
- Check that the test fails for the reason you think. A test that breaks by itself looks just like a limit.
- Only add a fix after running it.
