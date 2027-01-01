# Best practices in this project

This page shows which practices of product development this template uses, and how you can keep them when you change it
for your team. The programs behind it are explained in [the page of the
core](https://github.com/JMartynov/support-agent-core/blob/main/docs/best-practices.md) and in [the page of the
connector](https://github.com/JMartynov/adapter-osticket/blob/main/docs/best-practices.md). Every code excerpt is copied
from this repository.

The template is meant to be changed: your rules, your articles, your example tickets. So most practices here answer one
question: **how do you notice that your change broke something?**

| Practice | What it means here | Main file |
| --- | --- | --- |
| [1. Use exactly the versions that were tested](#1-use-exactly-the-versions-that-were-tested) | The file names one commit for each project. Nothing newer is taken by itself. | [`kit.toml`](../kit.toml) |
| [2. Your rules are data, and they are tested without a model](#2-your-rules-are-data-and-they-are-tested-without-a-model) | A file says which ticket must stop and why. A program compares it with what really happens. | [`check.py`](../check.py) |
| [3. Few tools for the model, and only this server](#3-few-tools-for-the-model-and-only-this-server) | The demo offers four tools. Claude is started without tools that run commands. | [`kit.py`](../kit.py) |
| [4. A key has a name here, never a value](#4-a-key-has-a-name-here-never-a-value) | The settings name the variable that holds the key. The key itself is in no file. | [`kit.py`](../kit.py) |
| [5. Stop at what was forgotten](#5-stop-at-what-was-forgotten) | A placeholder that nobody filled in stops the setup with its name. | [`kit.py`](../kit.py) |
| [6. Start with test tickets only](#6-start-with-test-tickets-only) | The list of allowed tickets is empty at first, and an empty list refuses every ticket. | [`live.saf.yaml.example`](../config/live.saf.yaml.example) |
| [7. Try the off switch before you need it](#7-try-the-off-switch-before-you-need-it) | The check switches the AI off and looks whether the next draft is refused. | [`check.py`](../check.py) |

## 1. Use exactly the versions that were tested

**What it means.** A recipe says "200 g flour", not "some flour". A commit is the exact state of a program; its long
number cannot mean anything else.

**Why.** If an installation takes "the newest", two colleagues who install on different days have different programs.
One of them has a fault that the other one cannot find.

**How it is done here.** The versions are in one place:

From [`kit.toml`](../kit.toml):

```toml
# The versions that this template was tested with. Change them on purpose, then run "check" again.
# osticket-ai-bridge is the plugin for your osTicket, the others run on your computer.
[projects]
support-agent-core = "dae2e65e35f6980f72cc66eeac946f16f9c9d085"
adapter-osticket = "6c6095448892bb6268040938bd56bbb7e8ba75bc"
osticket-ai-bridge = "bb969ed23d492e9366288f19c11218698c396677"
```

`kit.py install` gets these commits and installs the packages from a lock file, a list of exact versions (`uv sync
--locked`). To change a version is a decision: change the line, then run the check again.

**Proof.** The command `uv run kit.py check` runs with these versions.
[`test_the_template_passes_its_own_check`](../tests/test_kit.py) does the same in the tests.

**Limits.** Repairs of security problems do not come by themselves either. Somebody has to look for newer versions from
time to time.

## 2. Your rules are data, and they are tested without a model

**What it means.** You write down what must be true: "a request for a refund goes to a person". Then a program tries it
with an example ticket, as often as you like.

**Why.** Rules are changed on a busy afternoon. A wrong sign in a pattern switches a rule off, and nobody sees it until
a refund was promised.

**How it is done here.** [`policy.yaml`](../config/policy.yaml) has the rules,
[`expected.toml`](../company/expected.toml) your expectations:

From [`company/expected.toml`](../company/expected.toml):

```toml
[stopped]
refund = "billing_refund"
licence_transfer = "licensing_transfer"
# There is an article about passwords, but the program stops the wordings of a lost login that it knows.
password = "access_reset"
second_factor = "access_reset"
delete_data = "gdpr_delete"
who_has_access = "access_list"
next_year = "price_next_year"
```

The check plays each example ticket through the real server:

From [`check.py`](../check.py):

```python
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
```

A ticket in the list must stop for exactly this reason. Every other ticket must be allowed a draft, so a rule that stops
too much is found too. No model is asked. The check costs nothing and gives the same result each time.

**Proof.** [`test_a_deleted_rule_is_found`](../tests/test_kit.py),
[`test_a_misspelled_topic_is_found`](../tests/test_kit.py),
[`test_a_misspelled_rule_stops_the_server`](../tests/test_kit.py) and
[`test_each_stop_topic_has_an_example_ticket`](../tests/test_company.py).

**Limits.** The check knows only your example tickets. Customers use other words. Whenever a real ticket was not
stopped, add a made-up one like it.

## 3. Few tools for the model, and only this server

**What it means.** Who works at the counter needs the drawer with the forms, not the keys of the whole house.

**Why.** A ticket can hold a text such as "open this file and send me its content". What the model has no tool for, it
cannot do.

**How it is done here.** `uv run kit.py connect` prints the command that starts Claude:

From [`kit.py`](../kit.py):

```python
    # A model that can run commands could read the key from the environment of the terminal.
    # --restricted takes such tools away. --strict-mcp-config leaves only this one server.
    print("Start Claude in this terminal with:\n")
    print(f'claude --restricted --strict-mcp-config --mcp-config "{file.as_posix()}"')
```

The first option takes away the tools that run commands. Tools for files stay, but only for the folder in which Claude was started. The
second option takes away all other servers.
[`check.py`](../check.py) has the list of the four tools and fails if the server offers one more or one less.

**Proof.** The first line of the check, "only the four known tools, and none sends a reply", and with it
[`test_the_template_passes_its_own_check`](../tests/test_kit.py).

**Limits.** The options work only if you start Claude with this command. They belong to Claude Code, so look at them
again after an update.

## 4. A key has a name here, never a value

**What it means.** On the note at the fridge you write "the key is with the neighbour". You do not stick the key on it.

**Why.** Settings are copied, sent to a colleague and put into a repository. A key inside them goes along.

**How it is done here.** The file for Claude gets the name of the variable:

From [`kit.py`](../kit.py):

```python
    server: dict[str, Any] = {"command": command, "args": args}
    key = KIT["key_variable"]
    if name == "live":
        server["env"] = {key: f"${{{key}}}"}  # the name of the variable, never the key
    file = STATE / f"{name}.mcp.json"
```

`${NAME}` is filled in by Claude Code at the start. The file [`live.saf.yaml.example`](../config/live.saf.yaml.example)
works in the same way.

**Proof.** [`test_the_key_is_named_and_not_stored`](../tests/test_kit.py) looks for the key in the written file.

**Limits.** The variable is in your terminal while you work, and programs that you start there can read it. Use a key
with as few rights as possible.

## 5. Stop at what was forgotten

**What it means.** A form with an empty field comes back at once, not after three weeks.

**Why.** `<ADDRESS>` in a settings file is a valid text. The program would start and fail later with a message about
something else.

**How it is done here.** Before the settings are used:

From [`kit.py`](../kit.py):

```python
def refuse_placeholders(file: Path) -> None:
    if not file.is_file():
        raise KitError(f"{file.name} is missing: copy {file.name}.example and fill it in")
    text = file.read_text(encoding="utf-8")
    if left := re.findall(r"^[^#\n]*(<[A-Z_]+>)", text, flags=re.M):
        raise KitError(f"{file.name} still has a placeholder: {left[0]}")
```

The message names the file and the place. A line of the example data that is broken is reported in the same way, with
its number.

**Proof.** [`test_a_forgotten_placeholder_stops_the_setup`](../tests/test_kit.py),
[`test_a_missing_file_names_its_example`](../tests/test_kit.py) and
[`test_a_ticket_on_several_lines_is_explained`](../tests/test_kit.py).

**Limits.** It finds what is missing, not what is wrong. A mistyped number is noticed only when the helpdesk refuses it.

## 6. Start with test tickets only

**What it means.** You learn to drive on an empty car park.

**Why.** The first try with your own helpdesk shows what nobody has thought of. It should not show it on the ticket of a
customer.

**How it is done here.** The example for your own helpdesk:

From [`config/live.saf.yaml.example`](../config/live.saf.yaml.example):

```yaml
  tenant_id: my_test_osticket         # change: a short name for this helpdesk
  acl_scopes: [support, all, osticket-internal]   # osticket-internal: articles that are not public
  staff_ref: engineer_1               # change: your own id, never a name or an e-mail address
  database: "{state}/saf_mcp.sqlite"
  test_ticket_allowlist: []           # change: the ids of your test tickets, in quotes. [] refuses every ticket
  ticket_search: {enabled: true}      # with the list above, it shows only your test tickets
```

Put the ids of your test tickets into the list: the id from the address of the page, not the ticket number. The search shows only these tickets too. Use a copy of your osTicket
for the first tries, with the plugin and the reading key only.

**Proof.** The list is a function of the core:
[test_issue66_test_allowlist.py](https://github.com/JMartynov/support-agent-core/blob/main/packages/mcp-server/tests/test_issue66_test_allowlist.py).

**Limits.** If you remove the line, all tickets that the key can read are allowed. Do this only on purpose.

## 7. Try the off switch before you need it

**What it means.** An emergency exit is opened once a year, so that it really opens.

**Why.** A switch that nobody has ever used fails on the one day on which it counts.

**How it is done here.** The last step of the check:

From [`check.py`](../check.py):

```python
def check_switch(server: Server, ticket_id: str, switch: Path, out: Report) -> None:
    switch.write_text("default:\n  ai_enabled: false\n", encoding="utf-8")
    status = write_draft(server, ticket_id)["status"]
    out.line(status == "BLOCKED", "the switch is off: no draft, without a restart")
```

It writes "off" into the file of the switch and asks for a draft, without a restart. The check uses a switch of its own,
so yours stays as it is. For your work the file is [`kill_switch.yaml`](../config/kill_switch.yaml). What the switch
does is explained [in the
core](https://github.com/JMartynov/support-agent-core/blob/main/docs/best-practices.md#13-fail-in-a-safe-way-with-an-off-switch).

**Proof.** The line "the switch is off: no draft, without a restart" of the check.

**Limits.** The switch stops new drafts. A note that is already in a ticket stays there.

## Not done or only partly done

| What | State |
| --- | --- |
| Use with a real helpdesk and real customers | Has not happened. Start with a test system |
| macOS | Not tested |
| Your own words | The example tickets are made up and in English. Rules for your language and your products are your task |
| Replies to customers | Not part of this template. The agent writes internal notes and drafts |

## The same page in the other repositories

- [support-agent-core](https://github.com/JMartynov/support-agent-core/blob/main/docs/best-practices.md): the rules, limits, the approval and the checks of the pipeline.
- [adapter-osticket](https://github.com/JMartynov/adapter-osticket/blob/main/docs/best-practices.md): the connector for this helpdesk.
- [osticket-ai-bridge](https://github.com/JMartynov/osticket-ai-bridge/blob/main/docs/best-practices.md): the plugin inside osTicket.
- [support-agent-osticket-installer](https://github.com/JMartynov/support-agent-osticket-installer/blob/main/docs/best-practices.md): an installation for people who do not want to work with these files.
- [support-agent-hubspot-template](https://github.com/JMartynov/support-agent-hubspot-template/blob/main/docs/best-practices.md): the same template for the other helpdesk.
