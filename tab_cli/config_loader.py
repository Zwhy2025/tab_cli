from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable, List

from .i18n import translate
from .models import CommandSpec, OptionSpec, ToolSpec


class ToolConfigError(RuntimeError):
    """Raised when a tool configuration file cannot be parsed."""


def _require_keys(mapping: dict, required: Iterable[str], context: str) -> None:
    missing = [key for key in required if key not in mapping]
    if missing:
        raise ToolConfigError(
            translate(
                "errors.missing_required",
                context=context,
                fields=", ".join(missing),
            )
        )


def _ensure_list(value: Any, context: str) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    raise ToolConfigError(translate("errors.expected_list", context=context))


def _load_yaml(path: Path) -> Any:
    try:
        import yaml  # type: ignore
    except ImportError as exc:
        raise ToolConfigError(translate("errors.yaml_dependency")) from exc

    with path.open("r", encoding="utf-8") as fh:
        try:
            data = yaml.safe_load(fh)
        except yaml.YAMLError as exc:  # type: ignore
            raise ToolConfigError(translate("errors.yaml_parse", error=exc)) from exc
    return data


def _normalise_option(raw: dict, context: str) -> OptionSpec:
    _require_keys(raw, ["name"], context)
    name = str(raw["name"])
    choices_raw = raw.get("choices", [])
    choices: List[str] = []
    if choices_raw is not None:
        if not isinstance(choices_raw, list):
            raise ToolConfigError(
                translate("errors.choices_list", context=context)
            )
        choices = [str(choice) for choice in choices_raw]
    return OptionSpec(
        name=name,
        choices=choices,
    )


def _normalise_command(raw: dict, context: str) -> CommandSpec:
    _require_keys(raw, ["name"], context)
    name = str(raw["name"])
    options = [
        _normalise_option(
            opt,
            translate("context.command_options", name=name),
        )
        for opt in _ensure_list(
            raw.get("options"),
            translate("context.command_options", name=name),
        )
    ]
    subcommands = [
        _normalise_command(
            cmd,
            translate("context.subcommand_entry", name=name),
        )
        for cmd in _ensure_list(
            raw.get("subcommands"),
            translate("context.command_subcommands", name=name),
        )
    ]
    examples_raw = raw.get("examples")
    examples: List[str] = []
    if examples_raw is not None:
        if not isinstance(examples_raw, list):
            raise ToolConfigError(
                translate("errors.examples_list", context=translate("context.command_examples", name=name))
            )
        examples = [str(example) for example in examples_raw]
    return CommandSpec(
        name=name,
        options=options,
        subcommands=subcommands,
        examples=examples,
    )


def load_tool_spec(path: str | Path) -> ToolSpec:
    """Load a tool specification from YAML or JSON."""

    path_obj = Path(path)
    if not path_obj.exists():
        raise ToolConfigError(translate("errors.config_missing", path=path_obj))

    if path_obj.suffix in {".yaml", ".yml"}:
        data = _load_yaml(path_obj)
    elif path_obj.suffix == ".json":
        with path_obj.open("r", encoding="utf-8") as fh:
            try:
                data = json.load(fh)
            except json.JSONDecodeError as exc:
                raise ToolConfigError(translate("errors.json_parse", error=exc)) from exc
    else:
        raise ToolConfigError(translate("errors.unsupported_file"))

    if not isinstance(data, dict):
        raise ToolConfigError(translate("errors.root_mapping"))

    tool = data.get("tool")
    if not isinstance(tool, dict):
        raise ToolConfigError(translate("errors.tool_section"))

    _require_keys(tool, ["name"], translate("context.tool_section"))

    name = str(tool["name"])
    version = str(tool.get("version", "0.1.0"))
    summary = str(tool.get("summary", ""))
    shell = str(tool.get("shell", "bash"))

    global_options = [
        _normalise_option(
            opt,
            translate("context.global_options"),
        )
        for opt in _ensure_list(
            tool.get("globals"),
            translate("context.globals_field"),
        )
    ]
    commands = [
        _normalise_command(
            cmd,
            translate("context.command_entry"),
        )
        for cmd in _ensure_list(
            tool.get("commands"),
            translate("context.commands_field"),
        )
    ]

    return ToolSpec(
        name=name,
        version=version,
        summary=summary,
        shell=shell,
        global_options=global_options,
        commands=commands,
    )
