from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(slots=True)
class OptionSpec:
    """Represents a single CLI option."""

    name: str
    choices: List[str] = field(default_factory=list)


@dataclass(slots=True)
class CommandSpec:
    """Represents a CLI command, including nested subcommands."""

    name: str
    options: List[OptionSpec] = field(default_factory=list)
    subcommands: List[CommandSpec] = field(default_factory=list)
    examples: List[str] = field(default_factory=list)


@dataclass(slots=True)
class ToolSpec:
    """Top-level description of a tool and its completion metadata."""

    name: str
    version: str = "0.1.0"
    summary: str = ""
    shell: str = "bash"
    global_options: List[OptionSpec] = field(default_factory=list)
    commands: List[CommandSpec] = field(default_factory=list)

    def all_commands(self) -> List[CommandSpec]:
        """Flatten command tree for iteration."""

        flattened: List[CommandSpec] = []

        def _collect(cmds: List[CommandSpec]) -> None:
            for cmd in cmds:
                flattened.append(cmd)
                if cmd.subcommands:
                    _collect(cmd.subcommands)

        _collect(self.commands)
        return flattened
