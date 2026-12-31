"""The set-up itself. The last tests need "uv run kit.py install" first."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import kit

HOME = Path(__file__).resolve().parent.parent


def copy_of_the_template(folder: Path) -> Path:
    """A copy with the same projects, so that a test can break a rule."""
    if not kit.ADAPTER.is_dir():
        pytest.fail("run 'uv run kit.py install' first")
    skipped = shutil.ignore_patterns("projects", ".state", ".git", ".venv", "tests")
    shutil.copytree(HOME, folder, ignore=skipped)
    script = (folder / "kit.py").read_text(encoding="utf-8")
    here = f"Path({kit.PROJECTS.as_posix()!r})"
    (folder / "kit.py").write_text(script.replace('HOME / "projects"', here), encoding="utf-8")
    return folder


def check(folder: Path) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(folder / "kit.py"), "check"]
    return subprocess.run(command, capture_output=True, encoding="utf-8", check=False)


def test_a_missing_file_names_its_example(tmp_path: Path) -> None:
    with pytest.raises(kit.KitError, match=r"copy live\.saf\.yaml\.example"):
        kit.write_config(tmp_path / "live.saf.yaml", "live")


def test_a_forgotten_placeholder_stops_the_setup(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(kit, "STATE", tmp_path)
    template = tmp_path / "live.saf.yaml"
    template.write_text("tenant_id: <YOUR_NAME>\n", encoding="utf-8")

    with pytest.raises(kit.KitError, match="YOUR_NAME"):
        kit.write_config(template, "live")


def test_the_template_passes_its_own_check(tmp_path: Path) -> None:
    result = check(copy_of_the_template(tmp_path / "kit"))

    assert result.returncode == 0, result.stdout + result.stderr


def test_each_setup_has_its_own_memory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(kit, "STATE", tmp_path)
    template = HOME / "config/demo.saf.yaml"

    texts = [kit.write_config(template, name).read_text("utf-8") for name in ("demo", "check")]

    for name, text in zip(("demo", "check"), texts, strict=True):
        assert f'database: "{(tmp_path / name).as_posix()}/saf_mcp.sqlite"' in text


def test_the_key_is_named_and_not_stored(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    key = kit.KIT["key_variable"]
    monkeypatch.setenv(key, "a-made-up-key")
    monkeypatch.setattr(kit, "STATE", tmp_path)
    monkeypatch.setattr(kit, "live", lambda: tmp_path / "live.saf.yaml")

    kit.connect("live")

    text = (tmp_path / "live.mcp.json").read_text(encoding="utf-8")
    assert f'"{key}": "${{{key}}}"' in text
    assert "a-made-up-key" not in text


def test_a_deleted_rule_is_found(tmp_path: Path) -> None:
    folder = copy_of_the_template(tmp_path / "kit")
    policy = folder / "config/policy.yaml"
    text = policy.read_text(encoding="utf-8")
    policy.write_text(re.sub(r"  price_next_year: \[.*\n", "", text), encoding="utf-8")

    result = check(folder)

    assert result.returncode == 1
    assert "FAIL  next_year: goes to a person" in result.stdout


def test_a_misspelled_topic_is_found(tmp_path: Path) -> None:
    folder = copy_of_the_template(tmp_path / "kit")
    policy = folder / "config/policy.yaml"
    text = policy.read_text(encoding="utf-8")
    policy.write_text(text.replace("- gdpr_delete", "- gdpr_delte"), encoding="utf-8")

    result = check(folder)

    assert result.returncode == 1
    assert "not in the list: gdpr_delte" in result.stdout


def test_a_misspelled_ticket_name_is_found(tmp_path: Path) -> None:
    folder = copy_of_the_template(tmp_path / "kit")
    expected = folder / "company/expected.toml"
    text = expected.read_text(encoding="utf-8")
    extra = '[stopped]\nservre_down = "outage"'
    expected.write_text(text.replace("[stopped]", extra, 1), encoding="utf-8")

    result = check(folder)

    assert result.returncode == 1
    assert "no such ticket: servre_down" in result.stdout


def test_a_ticket_on_several_lines_is_explained(tmp_path: Path) -> None:
    file = tmp_path / "tickets.jsonl"
    file.write_text('{"case_id": "a"}\n{\n  "case_id": "b"\n}\n', encoding="utf-8")

    with pytest.raises(kit.KitError, match=r"tickets\.jsonl, line 2: each line"):
        kit.refuse_broken_lines(file)


def test_a_misspelled_rule_stops_the_server(tmp_path: Path) -> None:
    folder = copy_of_the_template(tmp_path / "kit")
    policy = folder / "config/policy.yaml"
    text = policy.read_text(encoding="utf-8")
    policy.write_text(text.replace("stop_topics_high:", "stop_topic_high:"), encoding="utf-8")

    result = check(folder)

    assert result.returncode == 1
    log = (folder / ".state/check.saf.log").read_text(encoding="utf-8")
    assert "stop_topic_high" in log
