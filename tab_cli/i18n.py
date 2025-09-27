"""Lightweight internationalization utilities for Tab-CLI."""

from __future__ import annotations

import os
from typing import Dict

_SUPPORTED = {"en", "zh"}
_DEFAULT = "en"

_MESSAGES: Dict[str, Dict[str, str]] = {
    "en": {
        "cli.prog_description": "Generate command-line completion scripts from YAML/JSON configuration.",
        "cli.arg.config": "YAML/JSON configuration file for the tool",
        "cli.arg.shell": "Target shell type (bash only for now)",
        "cli.arg.output": "Directory to write completion scripts into",
        "cli.arg.filename": "Output file name (default: <tool>-completion.bash)",
        "cli.arg.stdout": "Print the generated script to stdout instead of writing a file",
       "cli.ensure_output_dir_is_file": "Output path {path} is a file; cannot write completion script.",
        "cli.unsupported_shell": "Only Bash completion scripts are supported right now.",
        "cli.write_success": "Completion script written to {target}",
        "cli.config_error": "Configuration error: {error}",
        "cli.internal_error": "Internal error: {error}",
        "errors.missing_required": "{context} missing required fields: {fields}",
        "errors.expected_list": "{context} must be a list",
        "errors.yaml_dependency": "PyYAML is required to load YAML files. Please install it with `pip install pyyaml`.",
        "errors.yaml_parse": "Failed to parse YAML: {error}",
        "errors.json_parse": "Failed to parse JSON: {error}",
        "errors.choices_list": "{context} choices must be a list of strings",
        "errors.examples_list": "{context} must be a list of strings",
        "errors.config_missing": "Configuration file not found: {path}",
        "errors.unsupported_file": "Only YAML or JSON configuration files are supported",
        "errors.root_mapping": "Configuration root must be a mapping/object",
        "errors.tool_section": "Configuration must contain a `tool` section",
        "errors.generator_shell": "The Bash generator only supports Bash completion scripts",
        "context.global_options": "global options",
        "context.command_entry": "command",
        "context.subcommand_entry": "subcommand of {name}",
        "context.command_options": "options of command {name}",
        "context.command_subcommands": "subcommands of {name}",
        "context.command_examples": "examples of command {name}",
        "context.globals_field": "tool.globals",
        "context.commands_field": "tool.commands",
        "context.tool_section": "tool section",
    },
    "zh": {
        "cli.prog_description": "根据 YAML/JSON 配置生成命令行补全脚本",
        "cli.arg.config": "工具的 YAML/JSON 配置文件",
        "cli.arg.shell": "目标 Shell 类型（目前仅支持 bash）",
        "cli.arg.output": "补全脚本输出目录",
        "cli.arg.filename": "输出文件名，默认为 <tool>-completion.bash",
        "cli.arg.stdout": "将补全脚本打印到标准输出，不写入文件",
        "cli.ensure_output_dir_is_file": "输出路径 {path} 是文件，无法写入补全脚本",
        "cli.unsupported_shell": "当前仅支持生成 Bash 补全脚本",
        "cli.write_success": "已生成补全脚本：{target}",
        "cli.config_error": "配置错误：{error}",
        "cli.internal_error": "内部错误：{error}",
        "errors.missing_required": "{context} 缺少字段：{fields}",
        "errors.expected_list": "{context} 应为列表",
        "errors.yaml_dependency": "需要安装 PyYAML 才能解析 YAML 配置，请执行 `pip install pyyaml`",
        "errors.yaml_parse": "解析 YAML 失败：{error}",
        "errors.json_parse": "解析 JSON 失败：{error}",
        "errors.choices_list": "{context} 的 choices 应为字符串列表",
        "errors.examples_list": "{context} 应为字符串列表",
        "errors.config_missing": "配置文件不存在：{path}",
        "errors.unsupported_file": "目前仅支持 YAML 或 JSON 配置",
        "errors.root_mapping": "配置文件的根节点必须是映射",
        "errors.tool_section": "配置文件需包含 tool 字段",
        "errors.generator_shell": "当前生成器仅支持 Bash 补全脚本",
        "context.global_options": "全局选项",
        "context.command_entry": "命令",
        "context.subcommand_entry": "{name} 的子命令",
        "context.command_options": "命令 {name} 的选项",
        "context.command_subcommands": "命令 {name} 的 subcommands",
        "context.command_examples": "命令 {name} 的 examples",
        "context.globals_field": "globals",
        "context.commands_field": "commands",
        "context.tool_section": "tool 字段",
    },
}

_current_language = _DEFAULT


def _normalise_language(value: str | None) -> str:
    """Normalize a language code to a supported language."""
    
    if not value:
        return _DEFAULT
    candidate = value.split(".")[0].lower().replace("-", "_")
    if candidate.startswith("zh"):
        return "zh"
    if candidate.startswith("en"):
        return "en"
    return _DEFAULT


def detect_language() -> str:
    """Detect the preferred language from system locale."""
    # Use system locale
    system = os.getenv("LANG")
    return _normalise_language(system)


def set_language(language: str | None = None) -> None:
    """Set the active language used for message lookups."""
    global _current_language
    _current_language = detect_language() if language is None else _normalise_language(language)


def get_language() -> str:
    """Get the currently active language code."""
    return _current_language


def translate(key: str, *, language: str | None = None, **params: object) -> str:
    """Translate a message key using the current or provided language."""
    lang = _normalise_language(language) if language is not None else _current_language
    catalog = _MESSAGES.get(lang)
    if catalog is None:
        catalog = _MESSAGES[_DEFAULT]
    template = catalog.get(key)
    if template is None:
        template = _MESSAGES[_DEFAULT].get(key, key)
    return template.format(**params)


def available_languages() -> tuple[str, ...]:
    """Return the list of supported language codes."""
    return tuple(sorted(_SUPPORTED))


# Initialize language based on environment as soon as the module loads.
set_language()
