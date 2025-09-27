"""Command-line interface for the Tab-CLI completion generator."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Iterable, List

from .config_loader import ToolConfigError, load_tool_spec
from .generator import bash as bash_generator
from .i18n import available_languages, set_language, translate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tab-cli-generator",
        description=translate("cli.prog_description"),
    )
    parser.add_argument(
        "config",
        type=Path,
        help=translate("cli.arg.config"),
    )
    parser.add_argument(
        "--shell",
        choices=["bash"],
        default="bash",
        help=translate("cli.arg.shell"),
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=Path("completion"),
        help=translate("cli.arg.output"),
    )
    parser.add_argument(
        "--filename",
        type=str,
        default=None,
        help=translate("cli.arg.filename"),
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help=translate("cli.arg.stdout"),
    )

    return parser


def ensure_output_dir(path: Path) -> None:
    if path.exists() and path.is_file():
        raise ToolConfigError(
            translate("cli.ensure_output_dir_is_file", path=path)
        )
    path.mkdir(parents=True, exist_ok=True)


def run(argv: List[str]) -> int:
    parser = build_parser()
    opts = parser.parse_args(argv)

    try:
        tool_spec = load_tool_spec(opts.config)

        if opts.shell != "bash":
            raise ToolConfigError(translate("cli.unsupported_shell"))

        script = bash_generator.render(tool_spec)

        if opts.stdout:
            sys.stdout.write(script)
            return 0

        ensure_output_dir(opts.output)
        filename = opts.filename or f"{tool_spec.name}-completion.bash"
        target = opts.output / filename
        target.write_text(script, encoding="utf-8")
        print(translate("cli.write_success", target=target))
        return 0
    except ToolConfigError as exc:
        print(translate("cli.config_error", error=exc), file=sys.stderr)
        return 1
    except Exception as exc:  # pragma: no cover
        print(translate("cli.internal_error", error=exc), file=sys.stderr)
        return 2


def main() -> None:
    sys.exit(run(sys.argv[1:]))


__all__ = ["build_parser", "run", "main"]
