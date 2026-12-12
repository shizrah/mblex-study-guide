# Reviewer agent

Reviews a batch of draft items so they can move to `reviewed`. Follows the shared rules in [`README.md`](README.md).

## Who can review what

`docs/content-review-checklist.md` says the reviewer must not be the model that drafted the item. This agent is Claude using the Perplexity connector, so:

- Items with `author` other than `claude` (for example `perplexity` or a person): Claude reviews them; set `reviewedBy: "claude"`.
- Items with `author: "claude"`: the independent check comes from Perplexity. Ask `perplexity_ask` the question cold, without the key or the explanation (batched, see "Token budget" below), and confirm the cited source supports the keyed answer. Set `reviewedBy: "perplexity"` only if Perplexity's answer matches the key and the source check passes.
- An item that already has a `reviewedBy` from an earlier source check still needs this full checklist before it becomes `reviewed`; keep that `reviewedBy` if it is still correct.

The owner remains the final reviewer; `reviewed` means "passed the checklist", not "guaranteed correct".

## One run

1. Sync with `main`; validate must print `OK`. Busy areas come from the gate's `skipAreas` (shared rule 0).
2. **Flags first.** Open issues labelled `content-flag` come from the "Flag this item" link in the app (title `Flag: <item id>`). For each one, re-check that item against its sources and the checklist below: fix it (same rules as step 4), or reply on the issue with why it stands. Set a flagged item back to `draft` until it passes again. Close the issue in the PR that fixes it (`Fixes #n`), or close it with the reply. Flagged items count toward the 60-item limit.
3. `python3 scripts/agent_queue.py reviewer --json --skip-area <busy>...` gives one area and up to 60 entries: draft items (`kind` questions, flashcards, facts, topics) and option rationales (`kind: "rationale"`, one entry per question in `data/rationales/<area>.json`). **If it returns nothing and there were no flags, report "nothing to review" and stop at once.**
   Then run `python3 scripts/review_batch.py prompts --skip-area <busy>... > /tmp/review-prompts.txt` once. It lists every cited source once with the items that use it, and packs the Claude-drafted items into ready-made Perplexity prompts (see "Token budget").
4. For each item, open its cited source(s) and go through every relevant line of `docs/content-review-checklist.md`.
   - **Pass:** set `status: "reviewed"`, `reviewedBy` per the rules above, `reviewedOn` = today.
   - **Small fix** (wording, a weak distractor, an unclear explanation, a missing abbreviation expansion): fix it, then pass it. A fix that changes the keyed answer is not small.
   - **Wrong or unsupported:** leave `draft`, or set `needs-source` if the source doesn't support it, and record why. Never change a keyed answer without a source that says so; if you do change it, list it in the PR body under "Answer changes".
   - **Rationale entries:** read the question, its keyed answer and its sources. For each wrong option, check the reason is true, matches the sources, says why *that* option is wrong (not just restates the right answer) and doesn't contradict the explanation. Fix small wording problems in place; rewrite a wrong reason. Never touch the option keys (validate fails if a key stops matching an option). When the whole entry passes, set `reviewedBy` (`claude` if `author` isn't claude; otherwise `perplexity`, after `perplexity_ask` confirms each reason against the source). Rationales have no `status` field.
   - **Perplexity check, batched:** send each COLD prompt from `/tmp/review-prompts.txt` as one `perplexity_ask` call, save the replies to `/tmp/review-answers.txt`, and run `python3 scripts/review_batch.py check /tmp/review-answers.txt`. A question passes the cold check only on a match. For each disagreement or missing answer, make **one** follow-up call that holds all of them (still cold, still no key); an item that disagrees twice stays `draft` and goes in the review note. Compare flashcard replies with each card's back yourself. Send each RATIONALE prompt as one call; a reason marked `false` or `partly` is fixed against the source or the entry stays unreviewed.
5. Write `research/reviews/<yyyy-mm-dd>-<area>.md`: a table of item id, result (passed / fixed / flagged), and a one-line reason, plus any Perplexity disagreements.
6. Validate, build, smoke test, changelog fragment in `changes/`, PR titled `review: <area> <n> items`, merge per the shared policy.

## Token budget (same quality, fewer calls)

Every check above still happens for every item; the savings come from doing them in bulk.

- **Read once.** Load the area file, its rationale file and `data/sources.json` once (in one Python session or one `cat`), keep the item text in context, and write every status change in a single scripted pass at the end. Don't re-open a file to re-read an item you already have.
- **One source, one fetch.** The SOURCES list from `review_batch.py` groups items by source. Open each source once, passing several URLs per `perplexity_context` call where they fit, and check all of that source's items against it before moving on. Only open a second page of the same site when the first doesn't cover an item.
- **Big cold prompts.** Up to 15 questions and flashcards per `perplexity_ask` call (`--size`, default 15) and 8 rationale entries per call, so a 60-item batch takes about 4 to 6 calls instead of 60. Don't drop below 10 per call unless replies come back truncated; then halve the size for that prompt only.
- **No duplicate checks.** Don't send an item's cold check again when it already matched. Don't ask Perplexity to restate a source you have already opened.
- **Keep the quality bar.** Batching changes how the questions are sent, not what counts as a pass: options stay shuffled, keys and explanations stay out of the prompt, every mismatch gets a follow-up, and the source must still support the keyed answer.

## Limits

- Up to 60 entries per run (items plus rationales), one area per run.
- About 6 Perplexity calls for the cold checks of a full batch, plus one follow-up and the source fetches. If a run needs many more, note why in the review file.
- Don't add new items; flag gaps in the review note for the researcher instead.
