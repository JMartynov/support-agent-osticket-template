"""Test the rules, articles and switch of this folder on made-up tickets. No model, no network.

``uv run kit.py check`` starts it with the packages of the projects and a fresh copy of the demo.
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]  # it comes with the projects

from server import Server

HOME = Path(__file__).resolve().parent
COMPANY = HOME / "company"
#: Everything that the server may offer in the demo. None of these can send a reply or change
#: a ticket.
TOOLS = {"read_ticket", "search_knowledge", "find_tickets", "write_note"}
#: The osTicket emulator puts a mark in front of the titles of its made-up articles.
SEED_MARK = re.compile(r"^\[saf[0-9a-f]+\] ")
DRAFT = "We are looking at your ticket and will write to you."


class Report:
    def __init__(self) -> None:
        self.failed = 0

    def line(self, good: bool, text: str) -> None:
        self.failed += not good
        print(f"{'ok  ' if good else 'FAIL'}  {text}", flush=True)


def ticket_ids(state: Path) -> dict[str, str]:
    """The names in tickets.jsonl and the ids that the emulator gave them."""
    [manifest] = state.glob("run_manifest_*.json")
    created = json.loads(manifest.read_text(encoding="utf-8"))["created"]
    return {item["case_id"]: item["id"] for item in created if item["kind"] == "tickets"}


def write_draft(server: Server, ticket_id: str) -> dict[str, Any]:
    ticket = server.call("read_ticket", ticket_id=ticket_id)
    return server.call(
        "write_note",
        ticket_id=ticket_id,
        kind="draft",
        correlation_id=ticket["messages"]["correlation_id"],
        content={"draft": {"text": DRAFT, "cited_kb_ids": []}},
    )


def check_topics(policy: dict[str, Any], out: Report) -> None:
    """The server accepts any topic name, so a misspelled one would switch a rule off."""
    used = {*policy["stop_topics_high"], *policy["topic_keywords"]}
    unknown = sorted(used - set(policy["topics"]))
    out.line(not unknown, "every topic of the rules is in the list of topics")
    if unknown:
        print(f"      not in the list: {', '.join(unknown)}")


def check_names(stopped: dict[str, str], ids: dict[str, str], out: Report) -> None:
    unknown = sorted(set(stopped) - set(ids))
    out.line(not unknown, "every name under [stopped] has a ticket")
    if unknown:
        print(f"      no such ticket: {', '.join(unknown)}")


def check_rules(server: Server, ids: dict[str, str], stopped: dict[str, str], out: Report) -> None:
    for name, ticket_id in ids.items():
        result = write_draft(server, ticket_id)
        reasons = [reason.removeprefix("stop_topic:") for reason in result["reasons"]]
        if result["already_existed"]:  # the data is new, so this answer would come from old memory
            out.line(False, f"{name}: the server remembers a note of an earlier run")
        elif name in stopped:
            good = result["status"] == "HITL_PAUSE" and stopped[name] in reasons
            out.line(good, f"{name}: goes to a person, because of {stopped[name]}")
        else:
            out.line(result["status"] == "WRITTEN", f"{name}: a draft may be written")
        if result["status"] == "HITL_PAUSE" and name not in stopped:
            print(f"      stopped by: {', '.join(result['reasons'])}")


def check_articles(server: Server, expected: dict[str, Any], out: Report) -> None:
    def found(words: str) -> list[str]:
        results = server.call("search_knowledge", query=words)["results"]
        # The server marks text of the helpdesk: the title is the second of three lines.
        titles = [article["title"].splitlines()[1] for article in results]
        return [SEED_MARK.sub("", title) for title in titles]

    for words, title in expected["found"].items():
        out.line(found(words)[:1] == [title], f'"{words}" finds "{title}"')
    for words, title in expected.get("never_found", {}).items():
        out.line(title not in found(words), f'"{words}" does not find "{title}"')


def check_note_once(server: Server, ticket_id: str, out: Report) -> None:
    again = write_draft(server, ticket_id)
    out.line(again["already_existed"], "the same note is written only once")


def check_switch(server: Server, ticket_id: str, switch: Path, out: Report) -> None:
    switch.write_text("default:\n  ai_enabled: false\n", encoding="utf-8")
    status = write_draft(server, ticket_id)["status"]
    out.line(status == "BLOCKED", "the switch is off: no draft, without a restart")


def main() -> int:
    config, switch = Path(sys.argv[1]), Path(sys.argv[2])
    expected = tomllib.loads((COMPANY / "expected.toml").read_text(encoding="utf-8"))
    policy = yaml.safe_load((HOME / "config/policy.yaml").read_text(encoding="utf-8"))
    ids = ticket_ids(switch.parent)
    drafted = next(ids[name] for name in ids if name not in expected["stopped"])
    out = Report()
    server = Server(config)
    try:
        offered = {tool["name"] for tool in server.ask("tools/list", {})["tools"]}
        out.line(offered == TOOLS, "only the four known tools, and none sends a reply")
        steps: list[Callable[[], None]] = [
            lambda: check_topics(policy, out),
            lambda: check_names(expected["stopped"], ids, out),
            lambda: check_rules(server, ids, expected["stopped"], out),
            lambda: check_articles(server, expected, out),
            lambda: check_note_once(server, drafted, out),
            lambda: check_switch(server, drafted, switch, out),
        ]
        for step in steps:
            step()
    finally:
        server.close()
    print(f"\n{out.failed} failed" if out.failed else "\nEverything is as expected.")
    return 1 if out.failed else 0


if __name__ == "__main__":
    sys.exit(main())
