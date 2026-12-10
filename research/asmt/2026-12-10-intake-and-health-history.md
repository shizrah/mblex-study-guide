# Intake forms, health history and client interview (depth)

- Area: asmt
- Date: 2026-12-10
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add harder scenarios and edge cases)
- Question asked: perplexity_search (domains abmp.com, amtamassage.org, ncbtmb.org): 'massage therapy client intake form health history interview update every session red flags'; pages then opened with perplexity_context.

## Summary

Applied 2026-12-10 by the writer agent: 16 items added (asmt-f12..f14, asmt-c061..c066, asmt-q058..q064); asmt-q064 distractors and stem reworded.

The area already covers what intake is and why it comes first, so this note adds edge cases: how often to update a returning client's history, why medication timing matters, red-flag findings that stop a session, and the ABMP guidance to defer the whole session (not just avoid the area) when a blood clot is suspected. Red-flag lists come from one ABMP clinical column (Whitney Lowe); they match standard teaching but a medical source (e.g. StatPearls on cauda equina) would strengthen them. How often to repeat a full intake is professional advice, not a legal rule; some states set their own record rules.

## Sources

All URLs opened with `perplexity_context` on 2026-12-10 and checked against the findings below. None dropped.

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| abmp-health-intake-2017 | Is Your Health Intake on the Mark? (Massage & Bodywork, Jul/Aug 2017, Cynthia Williams) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/julyaugust-2017/your-health-intake-mark | professional | 2026-12-10 |
| abmp-superior-outcomes-2025 | Superior Outcomes (Massage & Bodywork, Winter 2025, Whitney Lowe) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/winter-2025/superior-outcomes | professional | 2026-12-10 |
| abmp-risky-business-2020 | Risky Business: From Daily Practice to COVID-19 (blog, 2020, Cal Cates) | ABMP | https://www.abmp.com/blog/risky-business-from-daily-practice-to-covid-19 | professional | 2026-12-10 |
| abmp-keeping-clients-safe-p1-2021 | Keeping Clients Safe (Massage & Bodywork, May/Jun 2021, Ben E. Benjamin) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/mayjune-2021/keeping-clients-safe | professional | 2026-12-10 |
| amta-appropriate-guidelines | Educating Massage Clients: What's Appropriate and What's Not | AMTA | https://www.amtamassage.org/publications/massage-today/appropriate-guidelines-massage/ | professional | 2026-12-10 |

## Findings

- Every returning-client session should open with a short (3 to 5 minute) verbal health update before the client gets on the table: how they felt after the last session, whether the problem changed, and whether medications changed. [abmp-health-intake-2017]
- Once or twice a year (every 6 to 12 months) a long-term client should complete a full new intake form as if new; updated records also protect the therapist. [abmp-health-intake-2017]
- Intake should record medication dose and frequency, not just the name, because the timing of a dose relative to the massage matters (examples given: diabetes, Parkinson's disease, pain relievers). [abmp-health-intake-2017]
- Take the history face to face where possible; if a form is completed in advance, review it and ask follow-up questions. Ask about current pain or injury, any diagnosis, other conditions, and medications or treatments that make tissue fragile or bruise easily. [abmp-keeping-clients-safe-p1-2021]
- Pain-relieving medication can change how a client reports pressure; for a one-time client work very gently. [abmp-keeping-clients-safe-p1-2021]
- Minimum intake questions (AMTA): surgeries, medical conditions, current medications, injuries, pain, skin conditions, allergies to products the therapist uses, and sensitive areas. [amta-appropriate-guidelines]
- A red flag is a sign or symptom that suggests a serious underlying condition outside the therapist's scope and needs immediate referral, not 'wait and see'. Examples: sudden or progressive neurological deficit, saddle anaesthesia, bowel or bladder dysfunction, severe night pain unchanged by position, new pain with unexplained fever, chills or night sweats, and one-sided calf swelling, heat and redness (possible deep vein thrombosis). [abmp-superior-outcomes-2025]
- If a blood clot is suspected, defer the whole session and send the client to their health care provider; massaging while 'avoiding the area' is still risky. Treat a client with a new, undiagnosed complaint as though they have the suspected condition until it is ruled out. [abmp-risky-business-2020]

## Proposed items

16 items. Existing items checked first to avoid near-duplicates.

```json
{
  "facts": [
    {
      "id": "NEW",
      "text": "Returning clients get a short verbal health update every session, before they get on the table, and a full new intake form every 6 to 12 months.",
      "sources": [
        {
          "id": "abmp-health-intake-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "text": "Intake records medication dose and timing, not just the name, because when a dose was taken can change how the client responds to massage.",
      "sources": [
        {
          "id": "abmp-health-intake-2017"
        },
        {
          "id": "abmp-keeping-clients-safe-p1-2021"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "text": "Red flags (saddle numbness, new bowel or bladder problems, sudden nerve deficits, night pain that does not change with position, pain with unexplained fever, one-sided calf swelling) mean no massage and prompt medical referral.",
      "sources": [
        {
          "id": "abmp-superior-outcomes-2025"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "flashcards": [
    {
      "id": "NEW",
      "front": "How often should a long-term client fill out a full new intake form?",
      "back": "Every 6 to 12 months, plus a short verbal update at every session.",
      "sources": [
        {
          "id": "abmp-health-intake-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "What is a red flag at intake?",
      "back": "A sign or symptom suggesting a serious condition outside scope; stop and refer promptly, don't wait and see.",
      "sources": [
        {
          "id": "abmp-superior-outcomes-2025"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Suspected undiagnosed blood clot: avoid the leg and massage the rest?",
      "back": "No. Defer the whole session and send the client to their health care provider.",
      "sources": [
        {
          "id": "abmp-risky-business-2020"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "'Waiting for a diagnosis' principle?",
      "back": "Treat a new, unexplained complaint as the suspected condition until a health care provider rules it out.",
      "sources": [
        {
          "id": "abmp-risky-business-2020"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "A client completed the health form online before arriving. Is intake done?",
      "back": "No. Review it with the client face to face and ask follow-up questions.",
      "sources": [
        {
          "id": "abmp-keeping-clients-safe-p1-2021"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Why ask when a client last took a pain reliever?",
      "back": "It can dull pain feedback, so pressure reports are less reliable; work more gently.",
      "sources": [
        {
          "id": "abmp-keeping-clients-safe-p1-2021"
        },
        {
          "id": "abmp-health-intake-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "questions": [
    {
      "id": "NEW",
      "stem": "A client has seen the same therapist weekly for two years. What should the therapist do before this week's session starts?",
      "options": [
        "Ask briefly about any changes in health, medications and how the last session felt",
        "Have the client complete a full new intake form, as at every visit",
        "Repeat last week's plan, since the chart shows no changes",
        "Read last week's notes and begin without asking questions"
      ],
      "answer": 0,
      "explanation": "Returning clients need a short verbal health update every session before they get on the table; a full new intake form is needed only every 6 to 12 months.",
      "sources": [
        {
          "id": "abmp-health-intake-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "During the interview, a client with low back pain mentions new numbness around the groin and trouble controlling their bladder. What should the therapist do?",
      "options": [
        "Not massage today and urge the client to seek medical care right away",
        "Massage gently and avoid the lumbar area",
        "Proceed with the session and reassess next week",
        "Apply heat to the low back and refer if it does not help"
      ],
      "answer": 0,
      "explanation": "Saddle numbness with new bladder dysfunction is a red flag for a serious nerve problem. Red flags call for prompt medical referral, not 'wait and see'.",
      "sources": [
        {
          "id": "abmp-superior-outcomes-2025"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A client's left calf is swollen, warm and red. They plan to see their doctor next week. What is the safest choice?",
      "options": [
        "Defer the session and advise them to see their health care provider now",
        "Massage everything except the left leg",
        "Use only light strokes on the calf",
        "Elevate the leg and continue with the full session"
      ],
      "answer": 0,
      "explanation": "One-sided calf swelling, heat and redness may be a deep vein thrombosis (DVT). ABMP advises deferring the whole session; working around the area is still risky because a clot can dislodge.",
      "sources": [
        {
          "id": "abmp-risky-business-2020"
        },
        {
          "id": "abmp-superior-outcomes-2025"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "Why should an intake form ask for medication dose and timing, not only the drug's name?",
      "options": [
        "The time of a dose relative to the session can change how the client responds",
        "It lets the therapist adjust the prescription if needed",
        "It is needed to calculate the session fee",
        "It allows the therapist to confirm the client's diagnosis"
      ],
      "answer": 0,
      "explanation": "ABMP notes that for conditions such as diabetes and Parkinson's disease, and for pain relievers, when a dose was taken matters. Therapists never adjust medication or diagnose.",
      "sources": [
        {
          "id": "abmp-health-intake-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A new client completed a detailed health form online before arriving. What should the therapist still do?",
      "options": [
        "Review the form with the client and ask follow-up questions",
        "Nothing more; the signed form completes the intake",
        "Ask the client to fill out the same form again on paper",
        "Skip the interview to save session time"
      ],
      "answer": 0,
      "explanation": "A form is a starting point. The history is best taken face to face, with follow-up questions about pain, injuries, diagnoses and medications.",
      "sources": [
        {
          "id": "abmp-keeping-clients-safe-p1-2021"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A client with neck pain says they have had a fever and night sweats for the past week. What should the therapist do?",
      "options": [
        "Refer the client for medical evaluation before giving massage",
        "Give a lighter massage focused on the neck",
        "Massage as planned and recommend fluids",
        "Ask the client to rate the pain and proceed if it is mild"
      ],
      "answer": 0,
      "explanation": "New pain with unexplained fever, chills or night sweats is a red flag that may signal infection or other serious disease, so the client needs medical evaluation first.",
      "sources": [
        {
          "id": "abmp-superior-outcomes-2025"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "At minimum, which question does AMTA list for a client intake?",
      "options": [
        "Allergies to anything the therapist may use",
        "The client's annual income",
        "The client's family members' diagnoses",
        "Which other therapists the client has seen"
      ],
      "answer": 0,
      "explanation": "AMTA's minimum intake covers surgeries, medical conditions, current medications, injuries, pain, skin conditions, allergies to products, and sensitive areas.",
      "sources": [
        {
          "id": "amta-appropriate-guidelines"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ]
}
```

## Corrections to existing items

| Item id | Problem | Suggested fix | Source |
|---|---|---|---|
| (none) | | | |

## Cross-check

`perplexity_ask` answered all 19 questions of this run cold (options reordered, no keys given) on 2026-12-10. It matched the keyed answer on every question in this note (questions 1-7). No disagreements.
