# support-agent-osticket-template

[![ci](https://github.com/JMartynov/support-agent-osticket-template/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/JMartynov/support-agent-osticket-template/actions/workflows/ci.yml) [![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE) [![Python 3.11 or newer](https://img.shields.io/badge/python-3.11%2B-blue)](docs/installation.md#what-you-need)

A template to set up the [Support Agent Framework](https://github.com/JMartynov/support-agent-core) for **osTicket** in a
company of your own. Claude reads a ticket, looks for the answer in your articles and writes an **internal note**; rules in code
decide which tickets go to a person, and no tool can send a reply or change a ticket.

> **Status:** an example, tested with made-up data only. On 31 December 2026 the steps for osTicket were also
> tried on an unmodified osTicket 1.18.5 in Docker. The projects have not been used with a real helpdesk yet. Do not
> connect it to a helpdesk with real customers.

The company in the examples is invented. All tickets and articles are made up.

## Which problem do you have?

| Problem | What helps here | Where |
| --- | --- | --- |
| I want to see what such an agent does, without an account | Twelve made-up tickets on your computer | `uv run kit.py demo` |
| Sensitive questions, such as refunds, must never get a draft | Rules in code, outside of the model | [Rules](docs/configuration.md#configpolicyyaml-the-rules) |
| I do not know whether my rules really work | A check with your own examples, without a model | `uv run kit.py check` |
| The answers must come from our articles | A search in your articles only | [Articles](docs/configuration.md#companyarticlesjsonl) |
| I want to stop everything at once | One file, without a restart | [Emergency switch](docs/configuration.md#configkill_switchyaml-the-emergency-switch) |
| I want to try it with osTicket, and safely | A list of test tickets, and everything else is refused | [Connect osTicket](docs/quick-start.md#connect-a-test-copy-of-your-osticket) |
| I do not want to work with files and commands | A program that asks and installs | [support-agent-osticket-installer](https://github.com/JMartynov/support-agent-osticket-installer) |

## Quick start

You need [Git](https://git-scm.com/), [uv](https://docs.astral.sh/uv/getting-started/installation/), about 500 MB of space, and
for the last step Claude Code. uv brings Python 3.11 or newer. Tested on Windows only. Details: [installation](docs/installation.md).

```bash
git clone https://github.com/JMartynov/support-agent-osticket-template.git
cd support-agent-osticket-template
uv run kit.py install        # gets the projects at the versions in kit.toml
uv run kit.py demo           # makes twelve tickets and shows their ids
uv run kit.py check          # tests rules, articles and switch, without a model
uv run kit.py connect demo   # shows the command that starts Claude
```

Run the command that the last step shows. In Claude, write, with an id from `demo`: "Read ticket 1 with the support
agent tools, look for an article, and save an internal note with a draft of the answer." With the expected output:
[quick start](docs/quick-start.md).

## Most used commands

| You want to | Command |
| --- | --- |
| start again after a change in `company/` | `uv run kit.py demo --reset` |
| test your rules | `uv run kit.py check` |
| read one ticket of your own osTicket, without a model | `uv run kit.py read 12345` |
| start Claude with your own osTicket | `uv run kit.py connect live` |
| run the tests | `uv run pytest` |

All commands: [docs/cli.md](docs/cli.md).

## Make it yours

Put your tickets and articles into `company/` and your rules into `config/policy.yaml`. Change one file, run
`uv run kit.py demo --reset` and `uv run kit.py check`, and commit. Close Claude first. Every file and setting:
[docs/configuration.md](docs/configuration.md).

## Something does not work

| You see | What to do |
| --- | --- |
| `the projects are missing` | `uv run kit.py install` |
| `close Claude first, it holds the demo` | Close Claude, then repeat |
| `already seeded: use 'list', or 'seed --reset'` | `uv run kit.py demo --reset` |
| `check` ends with `the server stopped, its log is ...` | Open this log. Its last line names the mistake, for example a misspelled name in `policy.yaml` |
| `the variable OSTICKET_READING_KEY is not set in this window` | Set it in the same terminal |
| `TICKET_NOT_IN_TEST_ALLOWLIST` | Add the id of your **test** ticket to `test_ticket_allowlist` in `config/live.saf.yaml` |

More: [docs/troubleshooting.md](docs/troubleshooting.md).

## Documentation

| Page | Content |
| --- | --- |
| [docs/README.md](docs/README.md) | Index of all pages, also of the other repositories |
| [Installation](docs/installation.md) | What you need, install, update, remove |
| [Quick start](docs/quick-start.md) | First note, then your own osTicket |
| [How it works](docs/how-it-works.md) | Parts, the way of a ticket, data, protection |
| [Settings](docs/configuration.md) | Every file and setting |
| [Commands](docs/cli.md) | Every command, option and exit code |
| [Troubleshooting](docs/troubleshooting.md) | Messages and solutions |
| [Best practices](docs/best-practices.md) | Why it is built this way, and how to keep that when you change it |

## Related repositories

| Repository | What it is |
| --- | --- |
| [support-agent-core](https://github.com/JMartynov/support-agent-core) | Core and server for Claude |
| [adapter-osticket](https://github.com/JMartynov/adapter-osticket) | Connector to osTicket |
| [osticket-ai-bridge](https://github.com/JMartynov/osticket-ai-bridge) | Plugin inside of osTicket |
| [support-agent-osticket-installer](https://github.com/JMartynov/support-agent-osticket-installer) | The same goal with an installation program |
| [support-agent-hubspot-template](https://github.com/JMartynov/support-agent-hubspot-template) | This template for HubSpot |

## Security and privacy

- Report a security problem as described in [SECURITY.md](SECURITY.md), not in a public issue.
- Ticket text goes to the model that you connect. Settle this with the person who is responsible for data protection before any
  real ticket is involved.
- Never commit a key. Git ignores `config/live.saf.yaml`, `.env`, `projects/` and `.state/`.
- Put only made-up or rewritten tickets into `company/`: no names, addresses, numbers or passwords.

## Disclaimer

This software is given away free of charge, as is and without warranty. The [licence](LICENSE) applies; this text does not limit
the rights that it grants. No support, updates or availability are promised.

The software uses AI. Results can be wrong, incomplete or unsafe and need review by a person before use. It is not designed
for emergencies or for medical, legal, financial or other high-risk decisions. You choose which data goes to an AI provider.
You are responsible for data protection, your accounts and the terms of the connected services.

This is an independent project, neither affiliated with nor endorsed by the owners of the named products. Product names belong to
their owners and only say what the software works with.

## Licence

MIT, see [LICENSE](LICENSE).

### Licence of contributions

By opening a pull request you offer your contribution under the licence of this repository. Sign off each commit
(`git commit -s`) to confirm the [Developer Certificate of Origin](https://developercertificate.org/): you may submit this code,
and your employer or others with rights to it agree. Check generated code for copied parts before you submit it.
