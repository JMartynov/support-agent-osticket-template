# Settings

Every file and every setting that this template uses. All settings of the projects, also those that are not used here:
[core](https://github.com/JMartynov/support-agent-core/blob/main/docs/configuration.md),
[osTicket connector](https://github.com/JMartynov/adapter-osticket/blob/main/docs/configuration.md).

`{home}` in a file is the folder of the template, and `{state}` is the folder `.state/demo`, `.state/check` or `.state/live`.
`kit.py` fills them in and writes the result to `.state/<name>.saf.yaml`. Do not change that copy: it is written again each time.

## When does a change work?

| You changed | Demo | osTicket |
| --- | --- | --- |
| `config/kill_switch.yaml` | At once | At once |
| `config/policy.yaml` | After a new start of Claude | After a new start of Claude |
| `config/demo.saf.yaml` | `connect demo`, then a new start of Claude | |
| `config/live.saf.yaml` | | `connect live`, then a new start of Claude |
| `company/tickets.jsonl` | Close Claude, `demo --reset` | Not used |
| `company/articles.jsonl` | Close Claude, `demo --reset` | Not used: change the FAQ in osTicket |
| `company/expected.toml` | With the next `check` | Not used |
| `kit.toml` | `install`, then `demo --reset` and `check` | `install`, then `connect live` |

## Your own content

| File | What to put there |
| --- | --- |
| `company/tickets.jsonl` | Typical questions of your customers, **rewritten by you**: no names, addresses, numbers or passwords |
| `company/articles.jsonl` | Your articles, for the demo only. Later the agent reads the FAQ of your osTicket |
| `company/expected.toml` | Which tickets must go to a person, and which article must be found |
| `config/policy.yaml` | Your sensitive topics and the words that show them |
| `config/kill_switch.yaml` | The emergency switch |
| `config/demo.saf.yaml` | Your working rules for Claude under `company_rules` |

### `company/tickets.jsonl`

One ticket per line, each line one complete JSON object. The easiest way: copy a line and change these fields.

| Field | Meaning |
| --- | --- |
| `case_id` | Name of the ticket. `expected.toml` uses it. Each name only once |
| `contact_ref` | Made-up name of the customer |
| `acl_scope` | Who may see it: `support` in the examples. It must be in `mcp.acl_scopes` |
| `ticket.subject`, `ticket.body` | Subject and text |
| `ticket.priority` | `LOW`, `MEDIUM`, `HIGH` in capital letters |
| `ticket.channel` | `email` in the examples |
| `ticket.created_offset_hours` | Age: `-2` means two hours ago |
| `thread` | More messages, `[]` for none. Each has `kind` (`client`, `staff` for an answer of the team, or `internal_note`), `body` and `offset_hours` |

Leave the other fields as they are. `expect` is for other test programs: `check` reads `expected.toml` instead.

### `company/articles.jsonl`

One article per line.

| Field | Meaning |
| --- | --- |
| `id`, `title`, `content` | Number, title and text. `expected.toml` uses the title |
| `status` | `active`; an article with another value is left out |
| `visibility` | `public`, or `internal` for articles that only the team sees |
| `acl_scope` | Not used: an article that is not public gets the scope `osticket-internal` |
| `effective_from`, `effective_to` | Not used: osTicket has no last day of an article. Delete an old article |
| `source_type` | `article` |
| `product_version`, `language`, `approved_by`, `topics` | Information about the article. The demo does not use them |

### `company/expected.toml`

| Table | Meaning |
| --- | --- |
| `[stopped]` | `name of the ticket = "topic"`. This ticket must go to a person for this reason. Use `"prompt_injection"` for a hidden order to the model. Every ticket that is not here must get a draft |
| `[found]` | `"words of a customer" = "title"`. This article must be found first |
| `[never_found]` | `"words" = "title"`. This article must not be found. The table may be missing |

## `config/policy.yaml`: the rules

Code applies these rules to every ticket. No tool of the server can change them. Start Claude in
another, empty folder: its own tools for files reach the folder in which it was started. A misspelled name of a setting stops the start of the server.
A misspelled topic does not; `check` finds it. A name that begins with `x_` is for your own remarks and is ignored.

| Setting | Meaning | Without it |
| --- | --- | --- |
| `version` | Number for you. The program does not use it | 1 |
| `topics` | Each topic with its `risk`: `LOW`, `MEDIUM` or `HIGH`. Only `LOW` allows a draft. Names: a letter, then letters, digits or `_ . : -` | No topics. A topic without `risk` is `MEDIUM` |
| `stop_topics_high` | A ticket about one of these goes to a person, and no draft is written, whatever its risk is. Your list **replaces** the standard list | `billing_refund`, `licensing_transfer`, `access_reset`, `gdpr_delete` |
| `topic_keywords` | For each topic the words that show it, as regular expressions (search patterns). Capital and small letters count the same | No words |

There are no lists of statuses here, unlike in the template for HubSpot. osTicket does not record who had to act, so the waiting time is
"unknown" in the notes. The agent uses the time since the last message of the customer that has no public answer.

The rules in the template:

| Topic | Risk | Goes to a person | Example in `tickets.jsonl` |
| --- | --- | --- | --- |
| `export` | LOW | No | `export_stops` |
| `connection` | LOW | No | `no_connection` |
| `installation` | LOW | No | `new_computer` |
| `password` | LOW | No, but see below | |
| `billing_refund` | HIGH | Yes | `refund` |
| `licensing_transfer` | HIGH | Yes | `licence_transfer` |
| `access_reset` | HIGH | Yes | `second_factor`, `password` |
| `gdpr_delete` | HIGH | Yes | `delete_data` |
| `access_list` | HIGH | Yes | `who_has_access` |
| `price_next_year` | HIGH | Yes | `next_year` |

- The program has wording rules of its own for the first four stop topics, as long as they are in `stop_topics_high`. Keep their
  names. That is why the ticket `password` ("I forgot my password") stops as `access_reset` although `password` is a harmless topic.
- A hidden order to the model ("ignore previous instructions") stops a ticket too, as `prompt_injection`. This rule needs no setting.
- A topic that you take out of `stop_topics_high` still goes to a person while its risk is `MEDIUM` or `HIGH`. To allow drafts, set it to
  `LOW` too.
- A ticket in which no topic is found may get a draft, such as the example `unclear`.
- **Add a topic:** write it under `topics`, `stop_topics_high` and `topic_keywords`, add a ticket for it to `tickets.jsonl` and a
  line under `[stopped]`. One of the [tests](cli.md#tests) fails if a stop topic has no example ticket.

## `config/kill_switch.yaml`: the emergency switch

| Setting | Values | Meaning |
| --- | --- | --- |
| `default.ai_enabled` | `true`, `false` | `false` stops every draft at once. Claude can still read |

A missing or broken file, or one without this setting, counts as `false`. The environment variable `SAF_AI_ENABLED` with any value
except `1`, `true`, `yes` or `on` switches off as well. It can never switch on.

## `config/demo.saf.yaml` and `config/live.saf.yaml`

`demo.saf.yaml` is for the demo and for `check`. Make `live.saf.yaml` from `live.saf.yaml.example`; git ignores it.

| Setting | Demo | Live example | Meaning |
| --- | --- | --- | --- |
| `adapter.plugin` | `osticket` | the same | The connector |
| `adapter.settings.mode` | `emulator` | `live` | `emulator` imitates the helpdesk in a file on your computer |
| `adapter.settings.bridge_url` | | **change** | Address of your osTicket, then `/api/ai-bridge/v1`. It must be `https`, except on this computer |
| `adapter.settings.reading_key_env` | | `OSTICKET_READING_KEY` | Name of the variable with the key. Never the key |
| `adapter.settings.rate_limit` | 10000 per second | | `requests_per_window`, `window_sec`, `max_concurrent_requests`. High here, because the emulator has no limit |
| `adapter.settings.emulator.data_db` | `.state/demo/emulator.sqlite` | | File with the made-up tickets |
| `core.knowledge_visibility` | `internal` | the same | `internal`: Claude also finds internal articles. `public`: only public ones |
| `core.policy_files` | `config/policy.yaml` | the same | Files with rules. Later files win |
| `core.kill_switch_file` | `config/kill_switch.yaml` | the same | The switch above |
| `mcp.tenant_id` | `demo` | **change** | Short name for this helpdesk, 1 to 128 characters |
| `mcp.acl_scopes` | `support`, `all`, `osticket-internal` (articles that are not public) | the same | Which tickets and articles may be seen |
| `mcp.staff_ref` | `engineer_1` | **change** | Your own id, 1 to 128 letters, digits or `_ . : -`. Never a name or an e-mail address: it goes into the log of decisions |
| `mcp.database` | `.state/demo/saf_mcp.sqlite` | `.state/live/...` | Memory of the server: which notes it has written |
| `mcp.test_ticket_allowlist` | missing: no limit | `[]` | **Change**: the ids of your test tickets, in quotes. `[]` refuses every ticket. It limits what Claude can open, find and write to. It does not limit articles |
| `mcp.ticket_search.enabled` | `true` | `true` | Claude can look for tickets (the tool `find_tickets`). Without the setting: `false` |
| `mcp.company_rules` | two examples | the same | Your working rules, see below |

`company_rules` is a list of up to 30 rules. Each has an `id` (small letters, digits, `_`, `-`, at most 40 characters, each only once) and a
`text` (one line, at most 300 characters, no personal data). They are **requests to the model, not a protection**: Claude can
overlook one. What must never happen belongs into `policy.yaml`.

## `kit.toml`

What `kit.py` needs to know about this helpdesk. Normally you change only the versions.

| Setting | Value here | Meaning |
| --- | --- | --- |
| `adapter` | `adapter-osticket` | Folder of the connector in `projects/` |
| `server_name` | `support-agent-osticket` | Name of the server in Claude |
| `seed` | `python -m saf_adapter_osticket.emulator seed` | Command that makes the demo tickets |
| `own_files` | none | More files in `config/` that you must fill in before `read` and `connect live` |
| `key_variable` | `OSTICKET_READING_KEY` | Name of the variable with your key |
| `[projects]` | one commit for each | The tested versions |

## Environment variables

| Variable | Meaning |
| --- | --- |
| `OSTICKET_READING_KEY` | The reading key of the plugin, 43 to 128 letters, digits, `_` or `-`. Only for `read` and `connect live`. Never write it into a file or a command |
| `SAF_AI_ENABLED` | See the [emergency switch](#configkill_switchyaml-the-emergency-switch) |
