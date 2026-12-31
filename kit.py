# /// script
# requires-python = ">=3.11"
# ///
"""Set up the support agent for one helpdesk. It uses only the standard library.

uv run kit.py install          get the projects at the tested versions, and their packages
uv run kit.py demo [--reset]   make the example tickets on this computer
uv run kit.py check            test the rules, articles and switch of this folder, without a model
uv run kit.py read <ticket>    read one ticket of your own helpdesk, without a model
uv run kit.py connect demo     show the command that starts Claude with the demo (or: connect live)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

HOME = Path(__file__).resolve().parent
PROJECTS = HOME / "projects"
STATE = HOME / ".state"
KIT = tomllib.loads((HOME / "kit.toml").read_text(encoding="utf-8"))
ADAPTER = PROJECTS / KIT["adapter"]
OWNER = "https://github.com/JMartynov"


class KitError(Exception):
    """A message for the person at the keyboard."""


#: uv would warn about the environment that kit.py itself runs in.
ENVIRONMENT = {name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"}
ENVIRONMENT["PYTHONUTF8"] = "1"


def run(*command: str, folder: Path = HOME) -> None:
    done = subprocess.run(command, cwd=folder, env=ENVIRONMENT, check=False)
    if done.returncode != 0:
        raise KitError(f"this command failed: {' '.join(command)}")


def in_adapter(*command: str) -> list[str]:
    """A command that runs with the packages of the projects."""
    if not (ADAPTER / ".venv").is_dir():
        raise KitError("the projects are missing: run 'uv run kit.py install' first")
    return ["uv", "run", "--no-sync", "--directory", ADAPTER.as_posix(), *command]


# ------------------------------------------------------------------ install


def install(source: str) -> None:
    for tool in ("git", "uv"):
        if shutil.which(tool) is None:
            raise KitError(f"{tool} is not installed")
    PROJECTS.mkdir(exist_ok=True)
    for name, commit in KIT["projects"].items():
        get_project(f"{source}/{name}", PROJECTS / name, commit)
    # The projects expect to lie next to each other, so the adapter finds the core by itself.
    run("uv", "sync", "--locked", folder=ADAPTER)
    print("\nInstalled. Next: uv run kit.py demo")


def get_project(address: str, folder: Path, commit: str) -> None:
    if not folder.exists():
        run("git", "clone", "--quiet", "--no-checkout", address, str(folder))
    else:
        run("git", "fetch", "--quiet", "origin", folder=folder)
    run("git", "checkout", "--quiet", "--detach", commit, folder=folder)
    print(f"{folder.name}: {commit[:7]}", flush=True)


# ------------------------------------------------------------------ configuration


def write_config(template: Path, name: str) -> Path:
    """Fill in the folders. The settings themselves stay in the template."""
    refuse_placeholders(template)
    state = STATE / name
    state.mkdir(parents=True, exist_ok=True)
    text = template.read_text(encoding="utf-8")
    text = text.replace("{home}", HOME.as_posix()).replace("{state}", state.as_posix())
    config = STATE / f"{name}.saf.yaml"
    config.write_text(text, encoding="utf-8")
    return config


def refuse_placeholders(file: Path) -> None:
    if not file.is_file():
        raise KitError(f"{file.name} is missing: copy {file.name}.example and fill it in")
    text = file.read_text(encoding="utf-8")
    if left := re.findall(r"^[^#\n]*(<[A-Z_]+>)", text, flags=re.M):
        raise KitError(f"{file.name} still has a placeholder: {left[0]}")


def live() -> Path:
    for name in KIT["own_files"]:
        refuse_placeholders(HOME / "config" / name)
    return write_config(HOME / "config/live.saf.yaml", "live")


def refuse_broken_lines(file: Path) -> None:
    for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), start=1):
        try:
            json.loads(line)
        except json.JSONDecodeError as error:
            message = f"{file.name}, line {number}: each line must be one complete JSON object"
            raise KitError(message) from error


def demo(reset: bool, name: str = "demo") -> Path:
    company = HOME / "company"
    for name_of_file in ("tickets.jsonl", "articles.jsonl"):
        refuse_broken_lines(company / name_of_file)
    command = [
        *KIT["seed"],
        *("--dir", str(STATE / name)),
        *("--fixtures", str(company / "tickets.jsonl")),
        *("--knowledge", str(company / "articles.jsonl")),
    ]
    if reset and (STATE / name).exists():
        # Everything goes, also the memory of the server: it would report notes that are gone.
        # The rename fails while Claude is running, so an open demo loses nothing.
        old = STATE / f"{name}.old"
        try:
            shutil.rmtree(old, ignore_errors=True)
            (STATE / name).rename(old)
            shutil.rmtree(old)
        except OSError as error:
            raise KitError(f"close Claude first, it holds the demo: {error}") from error
    done = subprocess.run(
        in_adapter(*command),
        capture_output=True,
        encoding="utf-8",
        env=ENVIRONMENT,
        check=False,
    )
    if done.returncode != 0:
        raise KitError(done.stderr.strip())
    config = write_config(HOME / "config/demo.saf.yaml", name)
    if name == "demo":
        print(done.stdout.strip())
        print("\nNext: uv run kit.py check, then: uv run kit.py connect demo")
    return config


# ------------------------------------------------------------------ check and connect


def check() -> None:
    config = demo(reset=True, name="check")
    # The check turns the switch off: it gets one of its own, and the real one stays as it is.
    switch = STATE / "check" / "kill_switch.yaml"
    switch.write_text("default:\n  ai_enabled: true\n", encoding="utf-8")
    real = (HOME / "config/kill_switch.yaml").as_posix()
    text = config.read_text(encoding="utf-8").replace(real, switch.as_posix())
    config.write_text(text, encoding="utf-8")
    command = in_adapter("python", str(HOME / "check.py"), str(config), str(switch))
    if subprocess.run(command, env=ENVIRONMENT, check=False).returncode != 0:
        raise KitError("the check failed, see above")


def read(ticket_id: str) -> None:
    config, key = live(), KIT["key_variable"]
    if not os.environ.get(key):
        raise KitError(f"the variable {key} is not set in this window")
    command = in_adapter("python", str(HOME / "read_one.py"), str(config), ticket_id)
    if subprocess.run(command, env=ENVIRONMENT, check=False).returncode != 0:
        raise KitError("nothing was read")


def connect(name: str) -> None:
    config = live() if name == "live" else write_config(HOME / "config/demo.saf.yaml", name)
    command, *args = in_adapter(
        "saf-mcp-server", "--transport", "stdio", "--config", config.as_posix()
    )
    server: dict[str, Any] = {"command": command, "args": args}
    key = KIT["key_variable"]
    if name == "live":
        server["env"] = {key: f"${{{key}}}"}  # the name of the variable, never the key
    file = STATE / f"{name}.mcp.json"
    servers = {"mcpServers": {KIT["server_name"]: server}}
    file.write_text(json.dumps(servers, indent=2) + "\n", encoding="utf-8")
    # A model that can run commands could read the key from the environment of the terminal.
    # --restricted takes such tools away. --strict-mcp-config leaves only this one server.
    print("Start Claude in this terminal with:\n")
    print(f'claude --restricted --strict-mcp-config --mcp-config "{file.as_posix()}"')
    if name == "live" and not os.environ.get(key):
        print(f"\nThe variable {key} is not set in this window. Claude needs it.", file=sys.stderr)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("install").add_argument(
        "--source", default=OWNER, help="where the projects are: an address or a folder"
    )
    commands.add_parser("demo").add_argument("--reset", action="store_true")
    commands.add_parser("check")
    commands.add_parser("read").add_argument("ticket")
    commands.add_parser("connect").add_argument("name", choices=("demo", "live"))
    args = parser.parse_args()
    try:
        if args.command == "install":
            install(args.source)
        elif args.command == "demo":
            demo(args.reset)
        elif args.command == "check":
            check()
        elif args.command == "read":
            read(args.ticket)
        else:
            connect(args.name)
    except KitError as error:
        print(f"kit: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
