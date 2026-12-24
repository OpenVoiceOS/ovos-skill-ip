# AGENTS.md

`ovos-skill-ip` is an OpenVoiceOS skill. It speaks the local IP address, the Wi-Fi network, the Wi-Fi signal and the public IP address.

## Map

| Path | Content |
| :--- | :--- |
| `__init__.py` | `IPSkill`: all the handlers |
| `locale/<language>/` | `.intent`, `.dialog` and `skill.json` files |
| `version.py` | The version, which the release workflow writes |
| `pyproject.toml` | Metadata and the entry point `ovos-skill-ip.openvoiceos` |
| `test/test_handlers.py` | Handler tests with a PHAL responder on a fake bus |
| `test/test_plugin.py`, `test/test_skill_loading.py` | Plugin discovery and loading |
| `test/end2end/` | Intent routing tests and utterance files |
| `docs/` | User pages and `check_examples.py` |

## Test and lint

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/
python3 docs/check_examples.py
```

| Workflow file | What it runs |
| :--- | :--- |
| `.github/workflows/build-tests.yml` | `pytest test` on the built package with the `test` extra |
| `.github/workflows/ovoscope.yml` | `pytest test/end2end/`, with the Adapt pipeline installed |
| `.github/workflows/coverage.yml` | `pytest test/` with the coverage of `ovos_skill_ip`, minimum 0 |
| `.github/workflows/lint.yml` | `ruff check`, which only reports. `actionlint` on the workflow files, where a finding fails the job |
| `.github/workflows/skill-check.yml` | Skill checks. A missing `en-US` fails the job |

The other workflow files check licences, dependencies and repository health, add labels to pull requests, and preview and publish releases.

## Rules that a test enforces

The tests are in `test/`.

- Each locale with `.intent` files has a `test/end2end/golden_utterances_<language>.jsonl` file.
- A golden row that does not reach its `intent_label` is a misroute. A row in a `negative_utterances_*.jsonl` file that reaches an intent of this skill is also a misroute. The test of a misroute is skipped, not failed.
- The run fails when the routing rate is below 85 % (`ovoscope_min_routing_rate` in `pyproject.toml`). The rate is the correct routes divided by the correct routes plus the misroutes. A negative row that reaches no intent of this skill does not count.

- The `en-US` dialogs of `ip`, `public_ip` and `last_ip_digits` share no phrasing, except `no_network_connection`. The test does not include `network_info_unavailable`, which `ip` and `last_ip_digits` also share.
- The PHAL request carries the session of the utterance and swaps `source` and `destination`.

## Rules

- Get the network data from PHAL, not from the skill process. On HiveMind the skill runs on the server.
- Do not edit the version block in `version.py`.
- Update `docs/` when you change an intent, a dialog name, a locale or a bus message.
