# Option rationales: why each wrong answer is wrong

After a question is answered, the app shows a short reason under every wrong option. These live in
`data/rationales/<area>.json`, separate from the area files so content and review edits there don't
conflict with rationale work.

```json
{
  "area": "asmt",
  "rationales": [
    {"id": "asmt-q001", "author": "claude", "why": {
      "Objective": "Objective holds what the therapist observes, measures or palpates. A pain rating the client gives is their own report."
    }}
  ]
}
```

- `why` maps the **exact option text** to a reason. The correct option is never listed here; its
  `explanation` in the area file covers it. If an option is reworded, `validate.py` fails until the key is
  updated, so a reason can never sit beside the wrong option.
- A rationale explains the question's own facts, so it inherits the question's `sources`. Don't add a new
  fact that the question's sources don't support. If a question is `needs-source`, so is its rationale.
- One or two plain sentences, no markup. Say what the option would mean or when it would be right, then why
  it doesn't fit this stem. Spell out abbreviations.
- Same scope rules as every item: no diagnosing, prescribing or joint manipulation as a "better" option.
- `author` is required; `reviewedBy` is optional and should be a different model or a person.
