# How it works

The template holds only your content, your settings and a small program, [`kit.py`](../kit.py). The work is done by the projects that
`install` downloads.

```mermaid
flowchart LR
    You["You"] --> Claude["Claude Code"]
    Claude <-- "four tools" --> Server["saf-mcp-server<br/>(support-agent-core)"]
    Rules["config/policy.yaml<br/>config/kill_switch.yaml"] --> Server
    Server <--> Connector["adapter-osticket"]
    Connector <--> Demo["Emulator: a file<br/>in .state/demo"]
    Connector <--> Live["osTicket with the<br/>plugin ai-bridge"]
    Server --> Memory["saf_mcp.sqlite<br/>in .state"]
```

*MCP* is the protocol with which Claude uses tools of other programs. The *emulator* imitates osTicket on your computer.

## The parts

| Part | Where | What it does |
| --- | --- | --- |
| Commands | [`kit.py`](../kit.py), [`kit.toml`](../kit.toml) | Installs, makes the demo, writes the configuration |
| Check | [`check.py`](../check.py) | Asks the server the questions of `expected.toml` |
| One ticket without a model | [`read_one.py`](../read_one.py) | For the first try with your own helpdesk |
| Small MCP client | [`server.py`](../server.py) | Starts the server and talks to it like Claude |
| Your content | [`company/`](../company) | Tickets, articles and expectations |
| Your settings | [`config/`](../config) | Rules, switch, configuration |
| Server and rules | [support-agent-core](https://github.com/JMartynov/support-agent-core/blob/main/docs/how-it-works.md) | Tools, checks, memory |
| Connector | [adapter-osticket](https://github.com/JMartynov/adapter-osticket/blob/main/docs/how-it-works.md) | Speaks with osTicket or with the emulator |
| Plugin | [osticket-ai-bridge](https://github.com/JMartynov/osticket-ai-bridge/blob/main/docs/how-it-works.md) | Runs in your osTicket and answers the connector. The demo does not need it |

## The way of one ticket

1. `demo` gives your made-up tickets and articles to the emulator.
2. `connect` writes the configuration with the folders of your computer, and shows the command for Claude.
3. Claude starts the server and calls `read_ticket`. The server masks secrets, marks the customer's text as data, and says which
   topic it found and which rule stops the ticket.
4. Claude calls `search_knowledge` and gets only articles that are allowed.
5. Claude calls `write_note` with a draft. Code decides what happens:

| Answer of the server | When | What is in the ticket |
| --- | --- | --- |
| `WRITTEN` | No rule stops the ticket | An internal note with the draft |
| `HITL_PAUSE` | A stop topic, a topic with the risk `MEDIUM` or `HIGH`, or a hidden order to the model was found | An internal warning without the draft: a person decides |
| `BLOCKED` | The emergency switch is off | Nothing |

6. The same request again writes nothing: the server remembers the note.

A person reads the note and answers the customer. No tool can send a reply or change a ticket.

## Where data is stored

| Place | What | When it goes |
| --- | --- | --- |
| `.state/demo/`, `.state/check/` | Made-up tickets, and the memory of the server | `demo --reset`; each `check` starts anew |
| `.state/live/` | Memory of the server: which notes it wrote | You delete it, for example after a new copy of osTicket |
| `.state/*.saf.yaml`, `.state/*.mcp.json` | Configuration with the folders of your computer. No key | Written again by `connect` |
| `.state/*.saf.log` | Log of `check` and `read` | Written again each time |
| osTicket | The internal notes | You delete them there |
| The provider of your model | Ticket text that Claude reads | According to your contract with the provider |

More: [stored data](https://github.com/JMartynov/support-agent-core/blob/main/docs/stored-data.md).

## What protects what

| Danger | Protection |
| --- | --- |
| A reply goes to a customer | There is no such tool. `check` fails if there is another tool than the four known ones |
| A draft about a sensitive topic | `policy.yaml`, applied by code. The model cannot switch it off |
| An order to the model in a ticket | The text is marked as data, and a known wording stops the ticket |
| A real ticket is opened by mistake | `test_ticket_allowlist`; an empty list refuses everything |
| The key is read by the model | The key is only in the terminal. `--restricted` takes away the tools that could read it |
| The key travels over a network | The connector accepts only `https`, except on this computer |
| The key is used from elsewhere | The plugin answers only the addresses in its settings |
| Everything must stop now | `kill_switch.yaml`, without a restart |

**What it does not protect against:** wordings that no rule knows, and a wrong draft that a person does not notice. More:
[threats](https://github.com/JMartynov/support-agent-core/blob/main/docs/threats.md).
