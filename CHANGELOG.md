# Changelog

## Unreleased

Fixes and hardening from a code review:

- **Crash fixed:** an `--acp-feed` JSONL file with a line that is valid JSON but not an object (for example `[1]`) raised an `AttributeError` traceback. It now exits `2` with a clear message. A JSON array of objects is also accepted.
- **Atom feeds:** `<link href="…"/>` and `<summary>` were not recognised, so every Atom product was reported as missing `link` and `description`. Both are read now.
- **XML safety:** feeds containing a `DOCTYPE`/`ENTITY` declaration are refused, which closes entity-expansion attacks on the standard-library XML parser.
- **Accessibility check:** a `<button>` whose only content is `<img alt="Add to cart">` was reported as unnamed. The alt text now names it.
- **`--fetch` honesty:** a page that could not be fetched used to vanish, leaving the HTML checks "skipped" with a message that said no HTML was supplied. They now say which page failed and why.
- **`--fetch` limits:** a response is read up to 5 MB, so a huge or endless response can't exhaust memory.
- **Speed:** robots.txt wildcard rules are compiled once instead of on every comparison; `--expect` lower-cases the page once.
- **Links:** every repository link now points to this account's projects; the parity tests run against [shubham-chinchalkar/digital-marketing-pro](https://github.com/shubham-chinchalkar/digital-marketing-pro), which carries the same script.
- **Housekeeping:** removed a docstring pointing at a test file that is not in this repository.

Added:

- `demo/`: `python demo/run_demo.py` audits the broken example site and a fixed one side by side (NOT_READY, then READY).
- `tests/test_regressions.py`, and a GitHub Actions workflow that runs the tests on Python 3.11, 3.12 and 3.13.

Known limitations (not changed): `--expect` applies to every `--html` page, so you can't require a phrase on only one of them; `--fetch` resolves DNS once to check the address and again to connect, so a hostile DNS server could still race the check.
