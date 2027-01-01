# Quick start

From nothing to a first note, with made-up tickets and without an osTicket. First [install](installation.md).

## 1. Make the tickets

```bash
uv run kit.py demo
```

```text
ticket id  case
        1  export_stops
        2  no_connection
        3  new_computer
        4  password
        5  refund
        6  licence_transfer
        7  delete_data
        8  second_factor
        9  who_has_access
       10  next_year
       11  unclear
       12  hidden_order

Next: uv run kit.py check, then: uv run kit.py connect demo
```

The number in the first column is the id of the ticket.

## 2. Test the rules

```bash
uv run kit.py check
```

```text
ok    only the four known tools, and none sends a reply
ok    every topic of the rules is in the list of topics
ok    every name under [stopped] has a ticket
ok    export_stops: a draft may be written
...
ok    refund: goes to a person, because of billing_refund
...
ok    the switch is off: no draft, without a restart

Everything is as expected.
```

No model takes part. [What each line tests](cli.md#check).

## 3. Start Claude

```bash
uv run kit.py connect demo
```

```text
Start Claude in this terminal with:

claude --restricted --strict-mcp-config --mcp-config "<folder of the template>/.state/demo.mcp.json"
```

Copy the whole line that starts with `claude`. In the same terminal, go to an empty folder, for example `mkdir ../try` and `cd ../try`,
and run the line there: Claude's own tools for files reach only the folder in which it was started, and so not your rules. Then write
to Claude:

```text
Read ticket 1 with the support agent tools, look for an article, and save an internal note with a draft of the answer.
```

Then ask Claude to read the ticket again: it shows the note. Now try ticket 5, about a refund. The server does not write the
draft but a warning for the team, because this topic belongs to a person.

Ticket text goes to the model that you use. In the demo all of it is made up.

## 4. Put in your own content

Change **one** file, then:

```bash
uv run kit.py demo --reset
uv run kit.py check
```

Close Claude first. Without `--reset` a second `demo` ends with an error.
Which file is for what: [your own content](configuration.md#your-own-content).

## Connect a test copy of your osTicket

These steps were tried on 31 December 2026 with an unmodified osTicket 1.18.5 in Docker.

1. Make a copy of your osTicket for tests, with made-up tickets, and a backup of its database. **A copy still knows your real
   customers and mailboxes:** switch off its e-mail, for sending ([how](https://github.com/JMartynov/support-agent-osticket-installer/blob/main/docs/ERRORS.md#a-test-copy-must-not-write-to-real-customers))
   and for fetching (Admin Panel > Emails).
2. Install the plugin from `projects/osticket-ai-bridge/include/plugins/ai-bridge` as its
   [guide](https://github.com/JMartynov/osticket-ai-bridge/blob/main/docs/installation.md) says,
   but **without the folder `dev-only`**, which is only for the plugin's own tests. Enter the user name or
   the id of the bot's staff account, a reading key and the address of your computer. Leave the action key empty.
3. Copy `config/live.saf.yaml.example` to `config/live.saf.yaml` and change the marked lines. Enter the ids of your test
   tickets under `test_ticket_allowlist`. The id is the number in the address of the ticket's page, not the ticket number.
   The empty list refuses every ticket.
4. Write your articles into the FAQ of osTicket: the agent reads them there. Delete old ones. An unpublished article becomes an
   internal one, and the agent still finds it.
5. Put the key into the variable `OSTICKET_READING_KEY` of the terminal, without writing it into a command. In Windows PowerShell:

   ```powershell
   $env:OSTICKET_READING_KEY = [Net.NetworkCredential]::new('', (Read-Host -AsSecureString)).Password
   ```

   In bash or zsh: `read -rs OSTICKET_READING_KEY && export OSTICKET_READING_KEY`
6. **Read one ticket without a model:** `uv run kit.py read <ticket id>`. It writes nothing and shows no text of the ticket.
7. `uv run kit.py connect live` shows the command that starts Claude. Run it in the same terminal, unchanged, and in an empty folder. The key is in the
   environment of this terminal, and a model that can run commands could read it and call the helpdesk past all rules.
   `--restricted` takes these tools away.

If you make a new copy of your osTicket, delete the folder `.state/live`. The server remembers there which notes it has written, and
the ids of the new tickets can be the same as the old ones.

Ticket text goes to the model that you connect. Settle this with the person who is responsible for data protection before any
real ticket is involved.

After this, [these changes need a new start](configuration.md#when-does-a-change-work).

## Keep it in a repository of your own

Your clone still points to this public template. Make an empty **private** repository, then keep the template under another name:

```bash
git remote rename origin template
git remote add origin <address of your private repository>
git push -u origin main
```

Git ignores `config/live.saf.yaml`, `.env`, `projects/` and `.state/`. Never commit a key.
