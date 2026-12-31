"""Your own tickets, articles and expectations fit together. Needs no projects."""

import json
import re
import tomllib
from pathlib import Path
from typing import Any

HOME = Path(__file__).resolve().parent.parent
EXPECTED = tomllib.loads((HOME / "company/expected.toml").read_text(encoding="utf-8"))


def rows(name: str) -> list[dict[str, Any]]:
    text = (HOME / "company" / name).read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


def test_each_ticket_has_its_own_name() -> None:
    names = [ticket["case_id"] for ticket in rows("tickets.jsonl")]

    assert len(names) == len(set(names))


def test_each_expected_ticket_exists() -> None:
    names = {ticket["case_id"] for ticket in rows("tickets.jsonl")}

    assert set(EXPECTED["stopped"]) <= names


def test_each_expected_article_exists() -> None:
    articles = {article["title"] for article in rows("articles.jsonl")}

    assert {*EXPECTED["found"].values(), *EXPECTED.get("never_found", {}).values()} <= articles


def test_each_stop_topic_has_an_example_ticket() -> None:
    policy = (HOME / "config/policy.yaml").read_text(encoding="utf-8")
    [names] = re.findall(r"^stop_topics_high:\n((?:  - .*\n)+)", policy, flags=re.M)

    stopped = set(EXPECTED["stopped"].values()) - {"prompt_injection"}

    assert set(re.findall(r"\w+", names)) == stopped


def test_the_example_data_holds_no_address_and_no_phone_number() -> None:
    text = "".join(path.read_text(encoding="utf-8") for path in (HOME / "company").iterdir())

    assert re.findall(r"\S+@\S+|\+?\d[\d ()/-]{7,}\d", re.sub(r"\d{4}-\d\d-\d\d", "", text)) == []
