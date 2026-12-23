---
name: delegate
description: "Hands a heavy, self-contained task to the Claude API, paid from the user's monthly API credits and not this session's usage: digesting large files, logs or PDFs, long drafts and translations, the same job over many items at half price (batch), a second opinion from a fresh model. Use when the user asks to delegate or offload, and, where the user has allowed it, on Claude's own initiative for work a Fable or Opus sub-agent would do from files alone (fact checks, drafts, text reviews). Not for small tasks or work that must read, run or change things locally."
---

# delegate: heavy work on the Claude API

If `LOCAL.md` exists beside this file, or in `~/.claude/skills/delegate/`, read it: it holds this
machine's hosts, accounts and standing decisions (here: what the user has decided about delegating).

Script: `scripts/delegate.py` (run it directly; `uv` builds its environment on first use). Every command has
`--help`; `run --dry-run` and `batch submit --dry-run` show a request without sending it. Answers go to a file, so
only the part you read enters this session's context.

```bash
D=~/.claude/skills/delegate/scripts/delegate.py   # or skills/delegate/scripts/delegate.py in this repository
$D check                    # is the credential accepted; --ping also proves credits exist (a few tokens of Haiku)
$D run --prompt-file brief.md --file build.log --file spec.pdf --out result.md
$D run --prompt-file brief.md --file big.txt --count      # exact input tokens and a price, nothing sent
$D batch submit spec.json   # then: $D batch collect BATCH_ID --out-dir results --wait
$D ledger --month 2026-12
```

Fact checks, text reviews and revisions of a script from files (a fixed kit of brief and
attachments per kind of job, the report shape, pairing with a local lookup, installing returned
files): [references/reviews-by-api.md](references/reviews-by-api.md), with `scripts/kit.sh` and
`scripts/unpack.py`.

## What the user decided, and what the credits are

Delegating spends the user's API credits, so it starts with the user's word: either a request for this job, or a
standing permission recorded in `LOCAL.md`. **Where the user has given that standing permission, delegate on
Claude's own initiative when the work can be done from files alone** (fact checks, text reviews, drafts,
revisions, digests), above all Fable-grade work, which no sub-agent does. Work that must read the repository, run
commands or look at pictures stays local. The spend rules below still hold, and a cut-off answer is a reason to
raise `--max-tokens`, not to resend blindly. If the user pauses delegating, they lift it, not Claude.

What the plan includes ([API credits for Max, Ultra, and Team plans](https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers),
read 2026-12-21): US$100 a month on Max, US$200 on Ultra, pooled per seat on Team. They refresh each billing cycle,
do not roll over, and do not pay for Claude Code. When they are gone, requests fail with "Your credit balance is
too low" and nothing is charged to the plan, unless the Console organization also holds purchased credits or
auto-reload, which is the user's money. The balance is not visible from here (Console, Billing, Promotional
credits), so:

- Say in your report what was delegated and the estimated cost (the summary line has `est_usd` and the month so far).
  Habit: `--count` before the first job of a kind, `ledger --month` after a batch, and that figure in the report.
- A job estimated above US$10 gets its figure shown to the user before it is sent (`--count` gives the input side).
  This threshold is Claude's default, not the user's; a figure from the user replaces it.
- On "credit balance is too low", stop and tell the user. A retry, or another key of the same organization, fails
  the same way.
- `DELEGATE_MONTHLY_CAP_USD` in the settings file is a hard stop the user can set; `--over-cap` only after they agree.

## The key

`DELEGATE_API_KEY` in `~/.config/delegate/env` (owner-only; also `DELEGATE_MODEL`, `DELEGATE_EFFORT`, the cap).
The script reads it. Do not print it, copy it, or put it in a brief or a sub-agent's prompt, and never export it
as `ANTHROPIC_API_KEY` in a shell profile or in Claude Code's settings: Claude Code would then run on the key and
draw on credits that do not cover it. If the key is missing or refused, ask the user to fill in the file
(`open -e ~/.config/delegate/env`); do not take a key through the chat.

## When to delegate

Only after the user has asked, or under a standing permission (above). Then, what suits the API and what does not:

| Delegate | Keep here |
|---|---|
| Reading far more than you need to keep: long logs, transcripts, many documents, big PDFs, returning a digest | Anything short enough that writing the brief costs more than doing it |
| Long output: drafts, translations, rewrites, test data, documentation | Work that must explore the repository, run commands or iterate against results |
| The same question over many items (batch: half price, answered within a day, usually within the hour) | A decision that depends on this conversation's history or the user's taste |
| A second opinion from a model that has not seen your reasoning | Material that must stay on this Mac (below) |

The API model has no tools here: it sees the brief and the attached files, nothing else. `--web` adds web search
and fetch on Anthropic's side (US$0.01 a search, 10 searches and 10 fetches unless `--web-max` says otherwise).

Not sent: credentials (the script refuses `.env`, key and certificate files), memory files, and anything the
user's instructions keep local, such as customer names and licence details from the VORTEX Reseller portal.
When a confidential source stands behind the work, attach the fact sheet derived from it, not the source itself,
and tell the user which internal documents were attached.

## The brief

The reader starts from nothing, so the brief carries what you would tell a capable colleague walking in cold:

1. The goal and what the result is for.
2. What is already known or ruled out, so it is not redone.
3. The task, and what makes it hard if a plain reading would miss it.
4. Constraints: scope, language (Traditional Chinese text still goes through `speak-human-tw` afterwards), what
   must not change.
5. The shape of the answer: sections, a table, a patch, JSON. Ask for claims tied to the file and line they come
   from, and for verified facts to be marked apart from inferences.

Attach files whole with `--file` (UTF-8 text, PDF, PNG/JPEG/GIF/WebP); they go before the brief, each in a
`<document path="…">` tag the brief can refer to. The tag carries the path relative to the folder you run from
(else `~/…`), so run from the project folder and the home folder's name stays here. Inside text files the home
folder's path is sent as `~` for the same reason; the brief is sent as written, so keep such paths out of it. Nothing is truncated: the context is 1M tokens, a PDF at most
32 MB and 600 pages. If the material is larger, split the task instead of trimming the input. The built-in system
prompt tells the model it cannot ask questions and should state its assumptions; `--system` replaces it.

## Models and effort

| `--model` | Resolves to | US$ per 1M in / out | When |
|---|---|---|---|
| `opus` (default) | the newest Opus the key lists (`claude-opus-5-6` on 2026-12-22) | 4 / 20 | Everything unless the user says otherwise |
| `fable` | the newest Fable (`claude-fable-5-2`) | 8 / 40 | The user asks for it, or agrees after you say why Opus fell short |
| `sonnet` | the newest Sonnet (`claude-sonnet-5-6`) | 2 / 10 | The user asks for cheaper bulk work |
| `haiku` | the newest Haiku (`claude-haiku-5-5`) | 0.10 / 0.50 (5× past a 100K-token prompt) | The user asks; simple extraction or labelling |

Always pass the family name, not an id, so each call uses the latest model of the family. The API has
no evergreen id: `claude-opus-5-6` is a pinned snapshot, so the script asks the Models API for the newest model of
the family on each call and falls back to its own table only when the list cannot be read. `check` prints what each
name means today. A full id still works when the user names one.

Prices read 2026-12-21; batch is half, and the script's estimate uses its own copy of this table (`PRICES`).
Effort defaults to `high`; `xhigh` for the hardest reasoning, `medium` or `low` for mechanical bulk. Thinking is
billed as output and counts toward `--max-tokens` (default 64,000, at most 128,000). Do not lower `--max-tokens` to save
money: at `high` on a task that asks for exact code edits over 100K+ tokens of input, three runs spent all
40,000 on thinking and returned nothing (US$3.86, 2026-12-22). Leave the default or raise it, and use `medium`
when the job is mostly finding and quoting. Long reviews on Fable at `high` used 33,000–56,000 output tokens:
give them `--max-tokens 100000` or more. A request a safety classifier
declines is re-run on the API's default fallback model unless `--no-fallback`; the summary names the model that
answered.

## Batch spec

```json
{"model": "opus", "effort": "medium", "max_tokens": 16000, "label": "episode-notes",
 "shared_files": ["style-guide.md"],
 "tasks": {"ep01": "Summarise …", "ep02": {"prompt_file": "briefs/ep02.md", "files": ["ep02/transcript.txt"]}}}
```

Paths are relative to the spec file. Task ids become file names (`results/ep01.md`; a failed item leaves
`ep01.error.json`). Shared files open every request as a cached prefix. Run `batch collect … --wait` in the
background: it polls once a minute and a batch can take up to 24 hours. Results stay on the API for 29 days. Batch
requests have no fallback model and no web tools.

## After the answer

Read the result file (the part you need), and check what it claims against the source before you build on it: it
is another model's draft, written without your context. The summary line and exit code say how it ended:

| Exit | Meaning | Do |
|---|---|---|
| 0 | Finished | Verify, then use |
| 3 | Declined (`refusal`) | Reword the brief; do not resend it unchanged |
| 4 | Cut off at `--max-tokens`, or a batch item failed | The partial text was kept; raise the ceiling or split the task |
| 5 | Batch still running | Collect later or with `--wait` |
| 6 | Monthly cap reached | Ask the user |
| 7 | No credential here, nothing sent | Do the job in a sub-agent of the session, by a named model; tell the user how to add the key |
| 1 | API error | The message says which: refused credential, model id, rate limit, credits, network |
| 2 | Bad arguments, an existing `--out` (use `--force` on purpose), a file it will not send | Fix the call |

Spend is logged to `~/.config/delegate/ledger.jsonl` (tokens, estimate, label, folder; no prompt or answer text).
The estimate comes from token counts; the Console's Cost page has what was charged.

## Not verified

Family aliases (2026-12-22): `check` resolved opus to `claude-opus-5-6` with the user's key, and a dry run built the
request on it; no message has been sent to Opus 5.6 or Sonnet 5.6 yet. The `fable` alias resolved to
`claude-fable-5-2` and was used live that afternoon: about twenty `run`s at effort `high`, each with eight or
more text attachments (52,000–475,000 tokens in), several at once as background jobs; none reached its output
ceiling and none met a rate limit. One returned whole files between markers, split by hand that day;
`unpack.py` was written afterwards and has been tried only on test answers; `kit.sh` only with `--dry-run`.

Built 2026-12-21 with SDK `anthropic` 2.23.0. Live with the user's key that day: `check --ping` (key accepted,
credits available) and one `run` on Opus 5.5 with an attached text file (264 tokens in, 61 out, about US$0.002).
Thirteen `run`s at once, each with five text files (about 55,000 tokens in, 9,000 out, US$0.40 a piece), all
finished in under ten minutes with no rate-limit error. Only against a local stand-in server so far: a paused turn resumed, refusal and its fallback, cut-off, the
no-credits error, batch submit and collect. Not run at all: `--web` (citations appended as a Sources list), PDF
and image attachments on the live API (still none as of 2026-12-22). Correct this section as each gets its first real use.
