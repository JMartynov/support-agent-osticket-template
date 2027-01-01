# Troubleshooting

Look for the text that you see. Messages of `kit.py` begin with `kit:`. Error codes in capital letters come from the server:
[list of the core](https://github.com/JMartynov/support-agent-core/blob/main/docs/errors.md). Errors of the connection to osTicket:
[list of the connector](https://github.com/JMartynov/adapter-osticket/blob/main/docs/errors.md).

## Install

| You see | Why | What to do | It works when |
| --- | --- | --- | --- |
| `git is not installed`, `uv is not installed` | The program is missing, or the terminal was open before you installed it | [Install it](installation.md#what-you-need) and open a new terminal | `git --version` and `uv --version` show a number |
| `this command failed: git clone ...` | No internet, no access, or a wrong `--source` | Read the message of git above it. Open the address in your browser | `install` shows the name and version of each project |
| `this command failed: git checkout ...` | You changed a file in `projects/`, or the commit in `kit.toml` does not exist | Delete the folder of this project in `projects/` and repeat `install`. Save your changes before | The same |
| `this command failed: uv sync --locked` | Packages could not be downloaded | Read the message of uv above it. Check internet and proxy | The last line is `Installed.` |
| `the projects are missing: run 'uv run kit.py install' first` | `install` did not run or did not end | Run it | `demo` shows the tickets |

## Demo and check

| You see | Why | What to do | It works when |
| --- | --- | --- | --- |
| `osTicket emulator: already seeded: use 'list', or 'seed --reset' to start again` | The demo exists already | Close Claude, then `uv run kit.py demo --reset`. Without a change in `company/` there is nothing to do | The tickets are shown |
| `close Claude first, it holds the demo` | A program has the files open. Seen on Windows | Close Claude, then repeat | The tickets are shown |
| `tickets.jsonl, line 13: each line must be one complete JSON object` | A ticket stands on several lines, or a comma, bracket or quotation mark is missing | Put the ticket on one line | `demo` shows it |
| `FAIL  <ticket>: goes to a person, because of <topic>` | The rule did not stop it, or for another reason | Compare the words of the ticket with `topic_keywords` of this topic | The line says `ok` |
| `FAIL  <ticket>: a draft may be written` and `stopped by: ...` | A rule stops a ticket that you did not expect | Is the rule right? Add the ticket under `[stopped]`. Else make the search pattern narrower | The line says `ok` |
| `FAIL  every topic of the rules ...` and `not in the list: ...` | A topic is misspelled. It would stop nothing | Use the same name in `topics`, `stop_topics_high` and `topic_keywords` | The line says `ok` |
| `FAIL  every name under [stopped] ...` and `no such ticket: ...` | A name in `expected.toml` is misspelled | Use the `case_id` of the ticket | The line says `ok` |
| `FAIL  "..." finds "..."` | Another article comes first, or none | Use the words of customers in the title or text of the article. Check `status` | The line says `ok` |
| A long Python message that ends with `the server stopped, its log is ...check.saf.log` | The configuration has a mistake | Open the log. Its last line names the mistake, see below | `check` shows its lines |

The last line of the log, for example:

| In the log | What to do |
| --- | --- |
| `unknown key 'stop_topic_high': did you mean 'stop_topics_high'?` | Correct the name in `policy.yaml` |
| `topic_keywords.export[0] is not a valid regular expression` | Correct the search pattern. `[0]` is the first one of the topic |

## Claude

| You see | Why | What to do |
| --- | --- | --- |
| `claude` is not found | Claude Code is not installed, or the terminal is older | [Install it](installation.md#what-you-need) and open a new terminal |
| `unknown option '--restricted'` or similar | Claude Code is too old | Update it. Do not leave the option out when you work with your own osTicket |
| Claude does not know the tools | It was started without the option `--mcp-config`, or `connect` was not repeated after you moved the folder | Run `connect` again and copy the whole line |
| Claude has no draft and says that a person must decide | A rule stopped the ticket. This is right for a sensitive topic | `check` shows which rule. Change `policy.yaml` only if the rule is wrong |
| `BLOCKED` for every draft | The switch is off | Look at `ai_enabled` in `config/kill_switch.yaml`, and at the variable `SAF_AI_ENABLED` |
| A new rule in `demo.saf.yaml` has no effect | Claude works with the copy in `.state` | Run `connect demo` again and start Claude again |

## Your own osTicket

| You see | Why | What to do | It works when |
| --- | --- | --- | --- |
| `live.saf.yaml is missing: copy live.saf.yaml.example and fill it in` | The file does not exist yet | Copy it, without `.example`, and fill it in | The next message, or the ticket |
| `... still has a placeholder: <...>` | A marked place was not filled in | Replace the text with the brackets | The same |
| `the variable OSTICKET_READING_KEY is not set in this window` | A variable counts only in the terminal where you set it | [Set it again](quick-start.md#connect-a-test-copy-of-your-osticket) in this terminal | `read` shows the ticket |
| `TICKET_NOT_IN_TEST_ALLOWLIST` | This id is not in `test_ticket_allowlist` | Add the **id**, the number in the address of its page, in quotes. Only test tickets | `read` shows the ticket |
| `OSTICKET_READING_KEY does not hold a key of 43 to 128 letters, digits, _ or -` in `.state/live.saf.log` | The key was cut, or has a space | Copy it again from the settings of the plugin | `read` shows the ticket |
| `bridge_url must end with /ai-bridge/v1` in the log | The address is not complete | Change only the part in `< >` of the example | `read` shows the ticket |
| The plugin refuses the program | Wrong key, or the address of your computer is not allowed | [List of the connector](https://github.com/JMartynov/adapter-osticket/blob/main/docs/errors.md#the-plugin-refuses-the-program) | `read` shows the ticket |
| The server says that a note exists, but the ticket has none | The server remembers a note of an earlier test copy with the same id | Delete the folder `.state/live` | The note is written |

## Report a problem

Open an [issue](https://github.com/JMartynov/support-agent-osticket-template/issues) with the command, the message and your
versions. Never send a key, a name of a customer or the text of a real ticket.
A security problem goes the way in [SECURITY.md](../SECURITY.md).
