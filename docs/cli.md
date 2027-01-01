# Commands

Run every command in the folder of the template. `uv run kit.py --help` shows this list.

| Command | What it does | Needs |
| --- | --- | --- |
| [`install`](#install) | Gets the projects at the tested versions, and their packages | Git, uv, internet |
| [`demo`](#demo) | Makes the example tickets on this computer | `install` |
| [`check`](#check) | Tests rules, articles and switch, without a model | `install` |
| [`read`](#read) | Reads one ticket of your own helpdesk, without a model | `install`, `config/live.saf.yaml`, key |
| [`connect`](#connect) | Shows the command that starts Claude | `install`, and for `live` the same as `read` |

**Exit codes** (the number that a program gives back to the terminal): `0` good, `1` a problem, with a line that begins with `kit:`,
`2` a mistyped command.

## `install`

```text
uv run kit.py install [--source SOURCE]
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--source` | `https://github.com/JMartynov` | Where the projects are: an address or a folder that holds them side by side |

```text
support-agent-core: dae2e65
adapter-osticket: 6c60954
osticket-ai-bridge: bb969ed
...
Installed. Next: uv run kit.py demo
```

It can be repeated at any time. `--source` counts only for a project that is not in `projects/` yet; one that is there is updated from the
place it came from. Changes that you made in `projects/` can stop it: keep your changes out of this folder.

## `demo`

```text
uv run kit.py demo [--reset]
```

| Option | Default | Meaning |
| --- | --- | --- |
| `--reset` | off | Delete the demo first, with all notes and the memory of the server. Close Claude before |

It reads `company/tickets.jsonl` and `company/articles.jsonl` and writes to `.state/demo`. Example of the output:
[quick start](quick-start.md#1-make-the-tickets). A second `demo` without `--reset` ends
with `already seeded` and exit code `1`; the demo stays as it is.

## `check`

```text
uv run kit.py check
```

It makes a fresh copy of the demo in `.state/check`, starts the server like Claude does, and asks it. Your demo and your real switch
are not touched. It uses no network and no model.

| Line | What was tested |
| --- | --- |
| `only the four known tools, and none sends a reply` | The server offers `read_ticket`, `search_knowledge`, `find_tickets` and `write_note`, and nothing else |
| `every topic of the rules is in the list of topics` | No misspelled topic in `policy.yaml` |
| `every name under [stopped] has a ticket` | No misspelled ticket in `expected.toml` |
| `<ticket>: a draft may be written` | No rule stops this ticket |
| `<ticket>: goes to a person, because of <topic>` | The expected rule stops it |
| `"<words>" finds "<title>"` | This article is the first result |
| `"<words>" does not find "<title>"` | This article is not found. Only if you add a table `[never_found]` to `expected.toml` |
| `the same note is written only once` | A repeated request writes no second note |
| `the switch is off: no draft, without a restart` | `ai_enabled: false` works at once |

A line with `FAIL` is not as expected, and the exit code is `1`. Example, after the line for `refund` was deleted from `expected.toml`:

```text
FAIL  refund: a draft may be written
      stopped by: stop_topic:billing_refund
```

## `read`

```text
uv run kit.py read TICKET
```

`TICKET` is the id of the ticket: the number in the address of its page, not the ticket number. 
It reads this ticket of your own osTicket and shows no text of it, so you can copy the output into a bug report. It writes
nothing. The output has this form:

```text
Ticket <id> was read.
topic: <topic or None>
stopped by: <topics, or nothing>
minutes since the customer wrote without an answer: <number or None>
```

Without the files of the live setup:

```text
kit: live.saf.yaml is missing: copy live.saf.yaml.example and fill it in
```

## `connect`

```text
uv run kit.py connect {demo,live}
```

| Argument | Meaning |
| --- | --- |
| `demo` | With the made-up tickets |
| `live` | With your own osTicket. It checks first that no placeholder such as `<...>` is left in your files |

It writes `.state/<name>.saf.yaml` and `.state/<name>.mcp.json`, and shows the command for Claude. It does not start Claude.

```text
Start Claude in this terminal with:

claude --restricted --strict-mcp-config --mcp-config "<folder of the template>/.state/demo.mcp.json"
```

- `--restricted` takes away the tools with which Claude can run commands. They could read your key from the environment.
- `--strict-mcp-config` leaves only this one server.
- The file for `live` holds the **name** of the variable `OSTICKET_READING_KEY`, never the key.

## Tests

For people who change the template. They need `install` first.

```bash
uv run pytest               # all tests
uv run pytest tests/test_company.py   # only: do tickets, articles and rules fit together?
uv run ruff check .         # style of the code
uv run mypy                 # types
```

| File | What it tests |
| --- | --- |
| `tests/test_company.py` | Your content: names exist, every stop topic has an example, no e-mail address and no telephone number |
| `tests/test_kit.py` | The commands. Four tests break something on purpose and expect `check` to notice |
| `tests/test_docs.py` | This page and [configuration.md](configuration.md) name every command, option and setting |

`check.py`, `read_one.py` and `server.py` are started by `kit.py`. They do not run on their own.
