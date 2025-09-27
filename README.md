# Tab-CLI

Tab-CLI generates Bash completion scripts from YAML or JSON descriptions. Model the command and subcommand hierarchy once to produce consistent completion behaviour without maintaining handwritten shell code.

## Highlights

- Describe command hierarchies in YAML or JSON and generate reusable Bash completion scripts
- Built-in support for global options, nested subcommands, and options with candidate lists
- Python package structure keeps concerns separated: config parsing in `tab_cli/config_loader.py`, Bash rendering in `tab_cli/generator/`, and localisation utilities in `tab_cli/i18n.py`

## Installation

For local development, install in editable mode:

```bash
pip install -e .
```

This exposes the `tab-cli-generator` command.

## Quick Start
### 1. Try the example CLI
You can also experiment with the bundled example tool:
```bash
./example/test_cli st

Tab Tab Tab!
```

### 2. Create the tool configuration
Follow these steps to create completions for your CLI tool.
Copy the example configuration as a starting point:
```bash
cp example/test_cli.yaml your-cli-tool.yaml
```

### 3. Adjust the configuration
Edit `your-cli-tool.yaml`:
- Change `tool.name` to your tool name (for example `your-cli-tool`)
- Add your global options to the `globals` list
- Define your command structure under `commands`
- Provide `choices` for options that should surface predefined candidates

### 4. Generate the completion script
```bash
tab-cli-generator your-cli-tool.yaml --output completion/
```

### 5. Load and use the completion
```bash
# Load the completion script
source completion/your-cli-tool-completion.bash

# Explore completions with Tab
```


## Command-line arguments

```text
usage: tab-cli-generator [-h] [--shell {bash}] [--output OUTPUT]
                         [--filename FILENAME] [--stdout]
                         config
```

## Configuration overview

- `tool.name`: name of the command that receives completions
- `tool.shell`: target shell (currently only `bash`)
- `tool.globals[]`: global options provided as strings (for example `--config`)
- `tool.commands[]`: top-level commands that can recursively define `subcommands`
- `commands[].options[]`: per-command options; use `choices` to surface candidate values

See `example/test_cli.yaml` for a complete configuration.

## Project Layout

- `tab_cli/cli.py`: command-line interface that wires parsing, i18n, and script generation
- `tab_cli/config_loader.py`: reads YAML/JSON specs into strongly-typed dataclasses defined in `tab_cli/models.py`
- `tab_cli/generator/bash.py`: renders Bash completion scripts from the tool model
- `tab_cli/i18n.py`: lightweight translation catalog with English and Chinese messages
- `example/`: runnable demo CLI (`test_cli`) and reference configuration (`test_cli.yaml`)
- `bin/tab-cli-generator`: repository-local entry point that ensures the package is on `PYTHONPATH`
