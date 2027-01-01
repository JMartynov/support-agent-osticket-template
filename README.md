# support-agent-osticket-template

A template to set up the [Support Agent Framework](https://github.com/JMartynov/support-agent-core) for **osTicket** in a
company of your own. It starts with made-up tickets on your computer and ends at a test copy of your osTicket.

Claude reads a ticket, looks for the answer in your articles and writes an **internal note**. Its tools cannot send
a reply or change a ticket. Rules in code decide which tickets go to a person.

> **Status:** an example, tested with made-up data only. On 31 December 2026 the steps below were also tried on an unmodified osTicket 1.18.5 in Docker. The projects have not been used
> with a real helpdesk yet. Do not connect it to a helpdesk with real customers.

The company in the examples is invented. All tickets and articles are made up.

## Try it

You need [Git](https://git-scm.com/), [uv](https://docs.astral.sh/uv/) and Claude Code. Tested on Windows only.

```bash
uv run kit.py install        # gets the projects at the versions in kit.toml
uv run kit.py demo           # makes twelve tickets and shows their ids
uv run kit.py check          # tests rules, articles and switch, without a model
uv run kit.py connect demo   # shows the command that starts Claude
```

Run the command that the last step shows. In Claude, write, with an id from the second step: "Read ticket 1 with the support
agent tools, look for an article, and save an internal note with a draft of the answer."

## Make it yours

| File | What to put there |
| --- | --- |
| `company/tickets.jsonl` | Typical questions of your customers, **rewritten by you**: no names, addresses, numbers or passwords |
| `company/articles.jsonl` | Your articles, for the demo only. Later the agent reads the FAQ of your osTicket |
| `company/expected.toml` | Which tickets must go to a person, and which article must be found |
| `config/policy.yaml` | Your sensitive topics and the words that show them |
| `config/kill_switch.yaml` | `ai_enabled: false` stops every draft at once |
| `config/demo.saf.yaml` | Working rules for Claude under `company_rules`. Copy them to `config/live.saf.yaml` later |

Change one file, run `uv run kit.py demo --reset` and `uv run kit.py check`, and commit. Close Claude first: it holds the files of the demo.
After a change of `demo.saf.yaml`, also run `uv run kit.py connect demo` again.

## Connect a copy of your osTicket

1. Make a copy of your osTicket for tests, with made-up tickets, and a backup of its database.
2. Install the plugin from `projects/osticket-ai-bridge/include/plugins/ai-bridge` as its
   [guide](https://github.com/JMartynov/osticket-ai-bridge#installation) says, but **without the folder `dev-only`**, which is only
   for the plugin's own tests. Enter the user name or the id of the bot's staff account, a reading key and the address of your computer. Leave the
   action key empty.
3. Copy `config/live.saf.yaml.example` to `config/live.saf.yaml` and change the marked lines. Enter the ids of your test
   tickets under `test_ticket_allowlist`. The id is the number in the address of the ticket's page, not the ticket number.
   The empty list refuses every ticket. The list limits which tickets Claude can open, find and write to. It does not limit
   help articles.
4. Write your articles into the FAQ of osTicket: the agent reads them there. Delete old ones. An unpublished article becomes an
   internal one, and the agent still finds it.
5. Put the key into the variable `OSTICKET_READING_KEY` of the terminal, without writing it into a command. In Windows PowerShell:

   ```powershell
   $env:OSTICKET_READING_KEY = [Net.NetworkCredential]::new('', (Read-Host -AsSecureString)).Password
   ```

   In bash or zsh: `read -rs OSTICKET_READING_KEY && export OSTICKET_READING_KEY`
6. Read one ticket without a model: `uv run kit.py read <ticket id>`. It writes nothing and shows no text of the ticket.
7. `uv run kit.py connect live` shows the command that starts Claude. Run it in the same terminal, unchanged. The key is in the
   environment of this terminal, and a model that can run commands could read it and call the helpdesk past all rules.
   `--restricted` takes these tools away.

After a change of `live.saf.yaml`, run `uv run kit.py connect live` again and start Claude again: the server reads a copy with the paths
of your computer. `policy.yaml` needs only a new start of Claude, and `kill_switch.yaml` works at once.

If you make a new copy of your osTicket, delete the folder `.state/live`. The server remembers there which notes it has written, and the ids of
the new tickets can be the same as the old ones.

Ticket text goes to the model that you connect. Settle this with the person who is responsible for data protection before any
real ticket is involved.

## What git ignores

`config/live.saf.yaml` and `.env` are ignored, and so are the folders `projects/` and `.state/`. Never commit a key.

Your clone still points to this public template. Make an empty **private** repository, then keep the template under another name:

```bash
git remote rename origin template
git remote add origin <address of your private repository>
git push -u origin main
```

## Tests

```bash
uv run pytest
```

They need `uv run kit.py install`. Four of them break something on purpose and expect `kit.py check` to notice.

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
