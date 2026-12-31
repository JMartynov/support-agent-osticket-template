"""Read one ticket of your own helpdesk through the server. No model, and nothing is written.

``uv run kit.py read <ticket id>`` starts it with the packages of the projects.
"""

from __future__ import annotations

import sys
from pathlib import Path

from server import Server


def main() -> int:
    config, ticket_id = Path(sys.argv[1]), sys.argv[2]
    try:
        server = Server(config)
    except RuntimeError as error:
        print(f"The server did not start. {error}")
        return 1
    try:
        ticket = server.call("read_ticket", ticket_id=ticket_id)
    except RuntimeError as error:
        print(f"The ticket was not read. {error}\nThe log of the server is {server.log}")
        return 1
    finally:
        server.close()
    times = ticket.get("times") or {}
    # No text of the ticket: this output is often copied into a chat or a bug report.
    print(f"Ticket {ticket_id} was read.")
    print(f"topic: {times.get('topic')}")
    print(f"stopped by: {', '.join(times.get('stop_topics') or []) or 'nothing'}")
    print(f"minutes since the customer wrote without an answer: {times.get('unanswered_min')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
