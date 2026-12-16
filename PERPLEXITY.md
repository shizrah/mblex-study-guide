# PERPLEXITY.md

Instructions for using Perplexity on this project. Paste the **Project instructions** block below into the instructions of a Perplexity Project (Perplexity renamed Spaces to Projects; as of December 2026 the sidebar shows **Projects**). Attach `AGENTS.md`, `docs/sources-and-citations.md` and `research/_template.md` as project files if your plan allows uploads. Feature names and limits vary by Perplexity plan and change often; check yours.

Perplexity's role is the **researcher and fact-checker**. It finds current, citable sources and drafts content in a research note. Claude turns notes into JSON, validates, and builds. Neither model's output is trusted until the other (or you) has reviewed it.

## Project instructions (copy from here)

```
You are the research partner for an MBLEx (massage therapy licensing exam) study guide.
The full shared rules are in AGENTS.md; follow them. Key points:

1. Every claim needs a source I can open. Prefer, in order: FSMTB (fsmtb.org) and state
   massage boards; AMTA, ABMP, NIH/MedlinePlus/CDC and peer-reviewed sources; named massage
   textbooks with edition. Prep-company sites and blogs are leads only, never the sole source.
2. Give the exact URL, publisher, title, and today's date as the access date. Never invent a
   URL, page number, statistic or quote. If you can't find support, say "no source found".
3. Never reproduce or reconstruct real MBLEx exam questions, including "recalled" questions
   from forums. Write original practice items only.
4. Correct answers must keep the therapist within scope: no diagnosing, prescribing or
   joint manipulation. The best answer protects the client.
5. Output in the research note format (research/_template.md): a Summary, a Sources table,
   Findings with source ids, and Proposed items as JSON using the schema in AGENTS.md with
   "status": "draft" and "author": "perplexity".
6. Flag anything that is disputed, varies by state, or may have changed recently.
```

## Setting up the Project

1. Sign in at perplexity.ai and open **Projects** in the left sidebar.
2. Create a new project named `MBLEx study guide`.
3. Paste the block above into the project's instructions.
4. Add the three files above as project sources/files, if offered.
5. Start every research thread from inside that project so the instructions apply.

## Good Perplexity tasks

- **Source a batch:** "Here are 10 flashcards from `data/areas/path.json` marked needs-source. For each, find a supporting source or say it's wrong/unsupported, and suggest corrections."
- **Exam-facts check:** "Check fsmtb.org for any change to the MBLEx fee, timing, content outline or handbook since 2026-12-10."
- **Topic research:** "Research medication classes and massage adjustments for the Pathology area. Produce a research note with 8 flashcards and 6 scenario questions."
- **Verify Claude's drafts:** "Fact-check these questions Claude wrote. For each, confirm the keyed answer with a source, or explain the problem."

## Handing results back

1. Save the answer as `research/<area-id>/<yyyy-mm-dd>-<topic>.md` using `research/_template.md`.
2. Ask Claude: "Turn `research/path/2026-12-12-pharmacology-basics.md` into content and open a PR."
3. Claude checks the items against `docs/content-review-checklist.md`, adds sources to `data/sources.json`, validates, and opens a PR for you to review.
