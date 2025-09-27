from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from ..i18n import translate
from ..models import CommandSpec, OptionSpec, ToolSpec

_ROOT = "__root__"


def _collect(tool: ToolSpec) -> dict:
    children: Dict[str, List[str]] = {_ROOT: []}
    options: Dict[str, List[str]] = {_ROOT: []}
    option_kind: Dict[str, str] = {}
    option_choices: Dict[str, List[str]] = {}

    for option in tool.global_options:
        options[_ROOT].append(option.name)
        _store_option(option, _ROOT, option_kind, option_choices)

    for command in tool.commands:
        children[_ROOT].append(command.name)
        _visit_command(
            command,
            parent_path=_ROOT,
            children=children,
            options=options,
            option_kind=option_kind,
            option_choices=option_choices,
        )

    return {
        "children": children,
        "options": options,
        "option_kind": option_kind,
        "option_choices": option_choices,
    }


def _store_option(
    option: OptionSpec,
    owner: str,
    option_kind: Dict[str, str],
    option_choices: Dict[str, List[str]],
) -> None:
    key = f"{owner}|{option.name}"
    if option.choices:
        option_kind[key] = "choices"
        option_choices[key] = option.choices


def _visit_command(
    command: CommandSpec,
    *,
    parent_path: str,
    children: Dict[str, List[str]],
    options: Dict[str, List[str]],
    option_kind: Dict[str, str],
    option_choices: Dict[str, List[str]],
) -> None:
    path = command.name if parent_path == _ROOT else f"{parent_path}:{command.name}"

    children.setdefault(path, [])
    options.setdefault(path, [])

    for option in command.options:
        options[path].append(option.name)
        _store_option(option, path, option_kind, option_choices)

    for child in command.subcommands:
        children[path].append(child.name)
        _visit_command(
            child,
            parent_path=path,
            children=children,
            options=options,
            option_kind=option_kind,
            option_choices=option_choices,
        )


def render(tool: ToolSpec) -> str:
    if tool.shell != "bash":
        raise ValueError(translate("errors.generator_shell"))

    collected = _collect(tool)

    def _format_dict(mapping: Dict[str, List[str]]) -> str:
        lines = []
        for key, values in mapping.items():
            if not values:
                continue
            unique = " ".join(sorted(dict.fromkeys(values)))
            lines.append(f"    [\"{key}\"]=\"{unique}\"")
        return "\n".join(lines)

    def _format_simple_dict(mapping: Dict[str, str]) -> str:
        items = []
        for key, value in mapping.items():
            escaped = value.replace("\\", r"\\").replace('"', r'\"')
            items.append(f"    [\"{key}\"]=\"{escaped}\"")
        return "\n".join(items)

    def _format_choices(mapping: Dict[str, List[str]]) -> str:
        lines = []
        for key, values in mapping.items():
            if not values:
                continue
            encoded = " ".join(values)
            lines.append(f"    [\"{key}\"]=\"{encoded}\"")
        return "\n".join(lines)

    # Build completion function
    completion_function = '_tabcli__complete_' + tool.name + '''() {
    local cur prev words cword
    _init_completion -s || return

    cur="${COMP_WORDS[COMP_CWORD]}"
    prev="${COMP_WORDS[COMP_CWORD-1]}"
    words=("${COMP_WORDS[@]}")
    cword=$COMP_CWORD

    local path="$_TABCLI_ROOT"
    for ((i=1; i<cword; i++)); do
        local token="${words[i]}"
        [[ $token == -* ]] && continue
        local children="${_TABCLI_CHILDREN[$path]}"
        if [[ -n $children && " $children " == *" $token "* ]]; then
            if [[ $path == "$_TABCLI_ROOT" ]]; then
                path="$token"
            else
                path="$path:$token"
            fi
        fi
    done

    local search_keys=("$path|$prev" "$_TABCLI_ROOT|$prev")
    for key in "${search_keys[@]}"; do
        local choices="${_TABCLI_OPTION_CHOICES[$key]}"
        if [[ -n $choices ]]; then
            COMPREPLY=( $(compgen -W "$choices" -- "$cur") )
            return
        fi
    done

    if [[ $cur == -* ]]; then
        local candidates="${_TABCLI_OPTIONS[$path]} ${_TABCLI_OPTIONS[$_TABCLI_ROOT]}"
        declare -A seen=()
        local -a opts=()

        local opt
        for opt in $candidates; do
            [[ -z $opt || -n ${seen[$opt]} ]] && continue
            seen[$opt]=1
            opts+=( "$opt" )
        done

        COMPREPLY=( $(compgen -W "${opts[*]}" -- "$cur") )
        return
    fi

    local subcommands="${_TABCLI_CHILDREN[$path]}"
    if [[ -n $subcommands ]]; then
        COMPREPLY=( $(compgen -W "$subcommands" -- "$cur") )
        return
    fi

    local fallback_opts="${_TABCLI_OPTIONS[$path]} ${_TABCLI_OPTIONS[$_TABCLI_ROOT]}"
    if [[ -n $fallback_opts ]]; then
        COMPREPLY=( $(compgen -W "$fallback_opts" -- "$cur") )
    fi
}'''

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    bash_script = f"""#!/usr/bin/env bash
# Generated by tab-cli (YAML edition)
# Tool: {tool.name} v{tool.version}
# Description: {tool.summary}
# Shell: {tool.shell}
# Generated on: {current_time}

[[ -n "$BASH_VERSION" ]] || return 0

if ! declare -F _init_completion >/dev/null 2>&1; then
    _init_completion() {{
        COMPREPLY=()
        return 0
    }}
fi

_TABCLI_TOOL_NAME={tool.name!r}
_TABCLI_TOOL_VERSION={tool.version!r}
_TABCLI_TOOL_SUMMARY={tool.summary!r}
_TABCLI_ROOT={_ROOT!r}

# child commands
declare -A _TABCLI_CHILDREN=(
{_format_dict(collected['children'])}
)

# options per command
declare -A _TABCLI_OPTIONS=(
{_format_dict(collected['options'])}
)

# option kinds
declare -A _TABCLI_OPTION_KIND=(
{_format_simple_dict(collected['option_kind'])}
)

# option choices
declare -A _TABCLI_OPTION_CHOICES=(
{_format_choices(collected['option_choices'])}
)

{completion_function}

complete -F _tabcli__complete_{tool.name} -o nospace {tool.name}
"""

    return bash_script
