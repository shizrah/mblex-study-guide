# Research agent

The research agent is a Claude Code run that finds the next gap in the study guide, researches it with cited sources, and opens a pull request with a research note, then merges it once checks pass (you chose this on 2026-12-10). It never edits `data/`, so a merged note changes nothing in the study guide until someone applies it.

It is one of six agents; see [`agents/README.md`](agents/README.md) for the team, the shared rules and the merge policy. It can run three ways, all following this file:

- **On demand:** in any Claude session on this repo, say "run the research agent" (or use the `mblex-research-agent` skill if you saved it).
- **On a schedule:** a Claude Code scheduled task that starts a fresh cloud session with the prompt "Follow docs/research-agent.md for one run."
- **For a specific topic:** "run the research agent on path / cancer-and-oncology".

Change how the agent behaves by editing this file in a PR. The schedule reads it fresh on every run.

## What "agent" means here

There is no separate program running in the background. An agent is a model given a goal, tools and a written procedure, deciding its own next step until the procedure is done. Here the model is Claude, the tools are the Perplexity connector (web search with citations), a page reader, git and the GitHub API, and the procedure is the "One run" section below. `scripts/research_queue.py` is ordinary code that picks the work, so the agent's choice of topic is predictable and you can check it yourself.

## Division of labour

| Step | Who | Writes |
|---|---|---|
| Pick the gap | `scripts/research_queue.py` | nothing |
| Research and verify sources | research agent (Claude + Perplexity connector) | `research/<area>/<date>-<topic>.md` |
| Review the note | you, after the fact (research PRs merge once checks pass) | comments or a follow-up PR |
| Apply the note to content | writer agent (`docs/agents/writer.md`) | `data/`, a `changes/*.md` fragment |
| Cross-review items | reviewer agent (`docs/agents/reviewer.md`), then you | `reviewedBy`, `status` |

Keeping the agent to `research/` means it can't collide with content work on `data/` in other branches, and nothing reaches the study guide until a note is applied.

## One run

1. **Sync.** Start from the latest `main`. Run `python3 scripts/validate.py`; if it doesn't print `OK`, stop and report that instead of researching.
2. **Check what's in flight.** List open PRs (`gh api repos/shizrah/mblex-study-guide/pulls?state=open`). Treat any topic slug that appears in an open PR's branch name or changed `research/` files as taken.
3. **Pick the task.** Run `python3 scripts/research_queue.py --json`. Take the first task that isn't taken, skipping tasks of kind `exam-facts`, `flagged-sources` and `stale-sources` (the freshness agent owns those). If the run was given a specific area/topic, use that instead. Don't re-research anything listed under `pendingNotes`.
4. **Research.** Each run takes the **top 3 untaken tasks** (2 if the first is large), one research note per topic, 10 to 20 proposed items each, all in one PR. Batching saves the fixed cost of starting a session.
   - Prefer `perplexity_search` restricted to good domains (for example `ncbi.nlm.nih.gov` (StatPearls, NCBI Bookshelf), `medlineplus.gov`, `niams.nih.gov`, `cdc.gov`, `nccih.nih.gov`, `amtamassage.org`, `abmp.com`, `ncbtmb.org`, `fsmtb.org`, state board sites). Use `perplexity_reason` only to summarise what the verified sources say.
   - **OpenStax is on hold** (2026-12-10): its pages now show CC BY-NC-SA and restrict feeding content into AI tools without permission. Until the owner confirms the licence, don't read OpenStax pages for new content and don't use OpenStax images. Existing citations stay as they are.
   - Source tiers are in `docs/sources-and-citations.md`. Third-party prep sites are leads only.
   - Exam logistics (fees, timing, outline, policies) must come from `fsmtb.org`.
5. **Verify every source.** Open each URL with `perplexity_context` (or a direct fetch) and confirm the page exists and says what the note claims. Drop any source that fails, redirects to something else, or doesn't support the claim. Record the access date as today. Never record a Perplexity answer link as a source.
6. **Write the note.** Copy `research/_template.md` to `research/<area>/<yyyy-mm-dd>-<topic-slug>.md` (use `exam/` for exam facts). Fill in:
   - `Researcher: claude (Perplexity connector, research agent)`, `Status: new`, and the queries used.
   - The Sources table, with ids shaped like those in `data/sources.json`. Reuse an existing id when it's the same page.
   - Findings in your own words, each with a source id.
   - Proposed items as JSON with `"id": "NEW"`, `"author": "claude"` and `"status": "draft"` (or `"needs-source"` where support is thin). Follow the writing style in `AGENTS.md`: scenario stems for asmt/eth/ben/prac, 3 or 4 plausible options, a correct answer that stays in scope and is the most conservative safe action.
   - Corrections to existing items, if the research shows one is wrong.
   - A short **Cross-check** line: ask `perplexity_ask` to answer each proposed question cold and note any disagreement with the keyed answer.
7. **Special task kinds.**
   - `depth`: the area is already at its target, so read its existing topics, cards and questions in `data/areas/<area>.json` first and propose only items that add something new (harder scenarios, edge cases, corrections). Fewer, better items beat near-duplicates.
   - `source-items`: find support for the listed item ids; put results in the Corrections table.
   - `replace-sources`: the listed items cite OpenStax, which is on hold (or a source listed in `heldSources` in `research/targets.json`, e.g. a moved page with no equivalent). Without reading OpenStax, find a permitted source (StatPearls / NCBI Bookshelf, NIH, CDC, Gray's Anatomy 1918, a professional body) that supports each item as worded. In the Corrections table give, per item, the source id(s) to add and "drop OpenStax"; flag items no permitted source supports (the writer will mark them `needs-source`). Up to 40 items per note; name the note `<date>-openstax-replacement-<n>.md` so later batches get new names.
   - `exam-facts`: open the current FSMTB candidate handbook and exam-content page; report only what changed (fees, timing, outline weights, policies) with the page and date. Changes to `data/areas.json` weights need your approval.
   - `stale-sources`: reopen each listed URL; list which still work, which moved (with the new URL) and which are gone.
8. **Check.** Run `python3 scripts/validate.py` (it must still print `OK`; the run shouldn't have touched `data/`).
9. **Open a PR.** Branch `research/<yyyy-mm-dd>-<first-topic-slug>` (or `agent/researcher/...`), one commit per note (`research: <area> <topic>`), push, and open one PR against `main` titled `research: <topic title>; <topic title>; ...`. The PR body lists the sources (verified/dropped counts), the number of proposed items, anything disputed or state-specific, and the cross-check result. Assign `shizrah`. Wait for the `validate` check to pass, then merge the PR (`gh api -X PUT repos/shizrah/mblex-study-guide/pulls/<n>/merge -f merge_method=squash`). Merge only a PR whose changes are all under `research/`; if anything else changed, or the check fails, leave it open and report why. Never push to `main` directly.
10. **Report.** End with a three-line summary: topic, PR link, and anything that needs your judgement.

## Limits and safety

- Up to 3 topics per run, one note each. If research on one topic turns up more than 20 good items, keep the best 20 and list the rest as follow-up topics in the note.
- If the Perplexity connector isn't available, stop and say so; don't research from memory.
- If fewer than two sources verify, still open the PR but mark every proposed item `needs-source` and say so at the top of the PR.
- Follow the hard rules in `AGENTS.md`: no real or "recalled" MBLEx questions, no textbook passages, no items whose answer has the therapist diagnose, prescribe or manipulate joints.
- The agent can't spend money, can't sign in to anything, and has no access beyond this repository and the Perplexity connector.

## Tuning

- Targets and the topic list live in `research/targets.json`. Add a topic by adding a `[slug, title]` pair; a topic is "covered" once a research note's filename contains its slug.
- Stale-source ages and the exam-facts recheck interval are also in `research/targets.json`.
- `python3 scripts/research_queue.py` with no flags prints the current queue as a table, so you can see what the agent will pick next.
