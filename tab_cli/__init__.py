"""Tab CLI core package for YAML-driven completion generation."""

from .models import CommandSpec, OptionSpec, ToolSpec
from .config_loader import load_tool_spec, ToolConfigError

__all__ = [
    "CommandSpec",
    "OptionSpec",
    "ToolSpec",
    "ToolConfigError",
    "load_tool_spec",
]
