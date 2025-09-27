# Repository Guidelines

## Project Structure & Module Organization
The Python package lives in `tab_cli/`, with `cli.py` exposing the CLI entry point, `config_loader.py` handling YAML/JSON parsing, `models.py` defining dataclasses, and `generator/bash.py` rendering Bash completions. Shared localisation helpers sit in `i18n.py`. Runtime scripts are mirrored under `bin/tab-cli-generator` for direct invocation. Developer-facing examples and sample configs live in `example/`, including `test_cli` and `test_cli.yaml` for quick experimentation. Project metadata is captured in `project.toml`; keep new assets close to the module they support.

## Build, Test, and Development Commands
Install dependencies in editable mode before hacking: `pip install -e .`. Regenerate a completion script from a spec with `tab-cli-generator path/to/spec.yaml --output completion/`. Use `./example/test_cli st` to exercise the shipped demo CLI and verify completions. When publishing artifacts, run `python -m build` to produce wheels (requires the `build` package).

## Coding Style & Naming Conventions
Target Python 3.8+ and keep modules PEP 8 compliant: four-space indentation, lowercase module names, and snake_case functions. Prefer dataclasses for structured data and keep type hints consistent with existing annotations. Translation keys follow dot-delimited scopes (e.g. `cli.arg.output`); reuse or extend them instead of hard-coding strings. Store new generators inside `tab_cli/generator/` with descriptive filenames.

## Commit & Pull Request Guidelines
This repository has no tracked history yet; adopt Conventional Commit prefixes (`feat:`, `fix:`, `chore:`) in imperative mood to keep the log searchable. Reference related issues in the body and note any config files touched. Pull requests should describe the change, include reproduction or verification commands, call out translation updates, and attach before/after excerpts of generated completion scripts when the output format changes.
