# <Topic>

- Area: <asmt | eth | ben | prac | path | kin | ap | exam>
- Date: YYYY-MM-DD
- Researcher: perplexity | claude | <name>
- Status: new | applied | rejected
- Question asked: <the prompt you used>

## Summary

Two to five sentences: what was found and anything uncertain, disputed, or state-specific.

## Sources

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| example-source-id | | | | official / professional / textbook / third-party | YYYY-MM-DD |

## Findings

- Finding in your own words. [example-source-id]
- Another finding. [example-source-id, p. 42]

## Proposed items

Use the schema in AGENTS.md. Leave ids as `NEW`; Claude assigns the next free ids.

```json
{
  "facts": [
    {"id": "NEW", "text": "", "sources": [{"id": "example-source-id"}], "status": "draft", "author": "perplexity"}
  ],
  "flashcards": [
    {"id": "NEW", "front": "", "back": "", "sources": [{"id": "example-source-id"}], "status": "draft", "author": "perplexity"}
  ],
  "questions": [
    {"id": "NEW", "stem": "", "options": ["", "", "", ""], "answer": 0, "explanation": "", "sources": [{"id": "example-source-id"}], "status": "draft", "author": "perplexity"}
  ]
}
```

## Corrections to existing items

| Item id | Problem | Suggested fix | Source |
|---|---|---|---|
