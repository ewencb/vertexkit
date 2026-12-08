# vertexkit

A d20 rules engine in Python, built on the System Reference Document (SRD
5.2.1).

![CI](https://github.com/ewencb/vertexkit/actions/workflows/ci.yml/badge.svg)

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
uv sync
```

## Development

```bash
uv run pytest           # tests
uv run ruff check       # lint
uv run ruff format      # format
uv run pyright          # type check
```

## Layout

```text
src/vertexkit/
  engine/      rules: dice, health, creatures, events
  frontends/   ways to play
tests/
```

## Licence and attribution

vertexkit's code is released under the MIT License. See `LICENSE`.

This work includes material from the System Reference Document 5.2.1 ("SRD
5.2.1") by Wizards of the Coast LLC, available at
<https://www.dndbeyond.com/srd>. The SRD 5.2.1 is licensed under the Creative
Commons Attribution 4.0 International License, available at
<https://creativecommons.org/licenses/by/4.0/legalcode>.

vertexkit is not affiliated with or endorsed by Wizards of the Coast.
