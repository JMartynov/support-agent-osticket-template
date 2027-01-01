# Installation

What you need, how to install, and how to update or remove it. What the other repositories need:
[overview in the core](https://github.com/JMartynov/support-agent-core/blob/main/docs/installation.md).

## What you need

| What | Version | Why | How to check | Where to get it |
| --- | --- | --- | --- | --- |
| Git | No minimum known. Used with 2.x | `kit.py install` downloads the projects with it | `git --version` | [git-scm.com](https://git-scm.com/) |
| uv | No minimum known. Tested with 0.13.7 | Runs Python and installs the packages | `uv --version` | [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/) |
| Python | 3.11 or newer | The language of all programs here | `uv python list` | uv downloads it if it is missing |
| Claude Code | One that knows `--restricted` and `--strict-mcp-config` | Only for the work with Claude. `demo` and `check` do not need it | `claude --help` | [code.claude.com](https://code.claude.com/docs/en/setup) |
| Internet | | Only for `install` | | |
| Free space | About 500 MB | The projects and their packages | | |

**Accounts and keys**

| What | Needed for | Who can give it |
| --- | --- | --- |
| Nothing | `install`, `demo`, `check`, `connect demo` | |
| An account for Claude | The work with Claude | You, or the administrator of your organisation |
| A **copy** of your osTicket for tests | `read`, `connect live` | The administrator of your osTicket. [What its server needs](https://github.com/JMartynov/osticket-ai-bridge/blob/main/docs/installation.md) |
| A reading key of the plugin | The same | The administrator of osTicket, in the settings of the plugin |

## Operating systems

| System | State |
| --- | --- |
| Windows | Tested |
| Linux | Prepared: the [automatic check](../.github/workflows/ci.yml) uses it. See its result on GitHub |
| macOS | Not tested |

## Install

The steps are the same in Windows PowerShell and in bash.

**1. Get the template.**

```bash
git clone https://github.com/JMartynov/support-agent-osticket-template.git
cd support-agent-osticket-template
```

Check: `git status` says `nothing to commit, working tree clean`.

**2. Get the projects and their packages.** This takes about half a minute if the packages are
already on the computer, and longer the first time.

```bash
uv run kit.py install
```

Check: the last lines are

```text
Installed. Next: uv run kit.py demo
```

**3. Test it.**

```bash
uv run kit.py check
```

Check: the last line is `Everything is as expected.`

Next: [quick start](quick-start.md).

## Where everything is

You do not have to put other repositories next to this one. `install` makes this picture:

```text
support-agent-osticket-template/
  kit.py  kit.toml            the commands, and the versions of the projects
  company/  config/           your content and your settings
  projects/                   made by "install", ignored by git
    support-agent-core/       the core and the server for Claude
    adapter-osticket/         the connector, with all packages in .venv/
    osticket-ai-bridge/       the plugin for your osTicket. Not used by the demo
  .state/                     made by the other commands, ignored by git
```

The exact versions (commits) are in [`kit.toml`](../kit.toml).

## Update, go back, remove

| You want to | Do this |
| --- | --- |
| get a newer version of the template | `git pull` (or `git pull template main` after [the change of the remote](quick-start.md#keep-it-in-a-repository-of-your-own)), then `uv run kit.py install` and `uv run kit.py check` |
| use another version of the projects | Write its commit under `[projects]` in `kit.toml`, then `install` and `check`. Only the versions in this repository were tested together |
| go back | Write the earlier commit, then `install` and `check` |
| delete the demo only | Close Claude, then delete the folder `.state` |
| remove everything | Close Claude, then delete the folder of the template |

What stays after that: packages in the cache of uv (`uv cache dir` shows the folder).
In osTicket the plugin and the notes that were written.
[Remove the plugin](https://github.com/JMartynov/osticket-ai-bridge/blob/main/docs/installation.md) there.
