"""The pages name every command, option and setting. Needs no projects."""

import re
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent


def page(name: str) -> str:
    return (HOME / "docs" / name).read_text(encoding="utf-8")


def help_of(*command: str) -> str:
    done = subprocess.run(
        [sys.executable, str(HOME / "kit.py"), *command, "--help"],
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    return done.stdout


def commands() -> list[str]:
    [names] = re.findall(r"^usage: kit\.py \[-h\] \{(.+?)\}", help_of(), flags=re.M)
    return str(names).split(",")


def test_each_command_has_a_section() -> None:
    sections = re.findall(r"^## `(\w+)`$", page("cli.md"), flags=re.M)

    assert sections == commands()


def test_each_option_is_described() -> None:
    options = {name for cmd in commands() for name in re.findall(r"--[a-z]+", help_of(cmd))}

    missing = {name for name in options - {"--help"} if f"| `{name}` |" not in page("cli.md")}

    assert missing == set()


def test_each_setting_is_described() -> None:
    files = [*HOME.glob("config/*.saf.yaml*"), *HOME.glob("config/test_account.yaml.example")]
    names = {"ai_enabled"}
    for file in files:
        if file.name == "live.saf.yaml":  # the reader's own file
            continue
        text = re.sub(r"#.*", "", file.read_text(encoding="utf-8"))
        names |= set(re.findall(r"(?:^[\s-]*|[{,]\s*)([a-z_]+):(?=\s|$)", text, flags=re.M))
    policy = (HOME / "config/policy.yaml").read_text(encoding="utf-8")
    names |= set(re.findall(r"^([a-z_]+):", policy, flags=re.M))
    kit = (HOME / "kit.toml").read_text(encoding="utf-8")
    names |= set(re.findall(r"^([a-z_]+) =", kit, flags=re.M))

    quoted = re.findall(r"`([^`\n]+)`", page("configuration.md"))
    described = set(re.findall(r"\w+", " ".join(quoted)))

    assert names - described == set()
