# CLAUDE.md

> Stacks on the workspace root `CLAUDE.md`, which loads by itself. Only what the code does not show.

Public composite GitHub Action, on the Marketplace as `readme-kit`, that turns one `profile.yml` into a set of animated SVG cards for a profile README. Consumers run `Sagargupta16/readme-kit-action@v1`.

`main` is at 1.1.4, but the latest release and the `v1` tag are still 1.1.3 (checked 2026-12-29).

## Run and check

```
uv run scripts/check.py    # ruff and pytest
uv run --no-project --with pyyaml==6.0.3 python readme_kit.py --config profile.example.yml --output-dir examples
```

The render downloads icons and logos, so it needs network. `tests/conftest.py` blocks `urlopen` in every test; use its `downloads` or `offline` fixture. `tests/test_publish.py` runs real git and takes about 30 s on Windows.

## Not visible in the code

- CI runs `scripts/check.py` on Python 3.12, 3.13 and 3.14. The `ruff`, `pytest` and `pyyaml` pins sit in its header, which Renovate does not read; bump them by hand. The PyYAML pin also appears in `action.yml`, `scripts/benchmark.py`, the README, `CONTRIBUTING.md` and this file, so bump them together. There is no ruff config on purpose.
- Re-render `examples/` whenever a card or `profile.example.yml` changes. The unit test and CI compare only file names, so stale colours or layout pass both.
- `docs/diagrams/pipeline.yaml` is the orrery spec behind the README figure. Never hand-edit `pipeline-dark.svg` or `pipeline-light.svg`: change the spec and re-render from an LF copy of it (the SVGs embed the spec, and CRLF adds `&#13;` to every line). `orrery verify docs/diagrams/pipeline.yaml` fails when an `evidence:` line has moved.
- The designs came from the profile repo's renderer, which has since moved to a newer look (`scripts/kit.py`, `scripts/cards/`); these cards do not follow it by themselves.

## Gotchas

- `readme_kit.py` and the `readme_kit/` package share a name on purpose: `action.yml` runs the file, and `import readme_kit` always gets the package. Never import from `readme_kit.py`.
- A new profile key goes into `SECTIONS` in `config.py` first. A new card type also needs a renderer, a `case` in `render_all`, a `CASES` entry in `tests/test_cards.py`, `profile.example.yml`, re-rendered `examples/`, and the README gallery and reference table.
- `:all:` followed by a space is a YAML mapping error: quote the whole `run:` value or use a block scalar.
- simple-icons is fetched at `@latest`, so a slug removed upstream becomes a warning and a button without an icon, not a failed run.
- The footer and divider are transparent, and the footer's light text reads only on GitHub's dark theme.
- In `subprocess` text mode on Windows, a newline written to stdin becomes CRLF, so `git mktree` would store file names ending in a carriage return. Keep `-z` and NUL-terminated lines.

## Rules here

- The example profile, `examples/` and the tests are public: no real customer, client metric or internal program name. `test_example_profile_names_no_customer_or_client_metric` checks the retired names; its base64 stripping means a re-render can still spell one inside an inlined logo, so keep the AWS logo at `sz=128` and grep the raw files after a re-render.
- Runtime stays standard library plus PyYAML: `action.yml` installs nothing else, so any other import breaks every consumer.
- Every profile string goes through `config.clean` at validation and `html.escape` at interpolation.
- Download only through `fetch.fetch_bytes` (allowlist, https only, size cap).
- Path flags go through `cli.confined`; read and write the path it returns. Tests that pass `tmp_path` files call `monkeypatch.chdir(tmp_path)`.
- Never loosen the guard in `publish.commit_to_branch`: it replaces a branch only when it is missing, or its tip has no parent and carries `MARKER`. A one-commit `main` has no parent either, which is why the marker is checked.
