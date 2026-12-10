# Professional boundaries: physical, emotional, financial, informational (depth)

- Area: eth
- Date: 2026-12-10
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add harder scenarios and edge cases)
- Question asked: perplexity_search (domains abmp.com, amtamassage.org, ncbtmb.org): 'massage therapist boundaries self-disclosure gifts social media dual relationship'; pages then opened with perplexity_context.

## Summary

Applied 2026-12-10 by the writer agent: 14 items added (eth-f09..f10, eth-c051..c056, eth-q049..q054).

The area already defines boundaries, the five types and the power differential, and covers gifts meant to influence decisions, so this note adds harder scenarios: the therapist venting to a sympathetic client, selling products, invasive personal questions, social media, and what to do when a client keeps crossing a boundary after it is stated. Sources are the NCBTMB code and standards plus ABMP articles; nothing here is state-specific.

## Sources

All URLs opened with `perplexity_context` on 2026-12-10 and checked against the findings below. None dropped.

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| ncbtmb-standards-of-practice | Standards of Practice | NCBTMB | https://ncbtmb.org/standards-of-practice/ | professional | 2026-12-10 |
| ncbtmb-code-of-ethics | Code of Ethics | NCBTMB | https://ncbtmb.org/code-of-ethics/ | professional | 2026-12-10 |
| abmp-code-of-ethics | ABMP's Code of Ethics for Massage Therapists | ABMP | https://www.abmp.com/abmp-s-code-of-ethics-for-massage-therapists | professional | 2026-12-10 |
| abmp-setting-boundaries-2022 | Setting Boundaries with Inappropriate Clients (Massage & Bodywork, Nov/Dec 2022, Ben E. Benjamin) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/novemberdecember-2022/setting-boundaries-inappropriate-clients | professional | 2026-12-10 |
| abmp-power-differential-2018 | The Client-Therapist Power Differential (Massage & Bodywork, Mar/Apr 2018, Laura Allen) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/marchapril-2018/client-therapist-power-differential | professional | 2026-12-10 |
| abmp-sexual-assault-2026 | How Therapists Can Protect Themselves from Sexual Assault (Massage & Bodywork, Autumn 2026) | ABMP / Massage Ethics Council | https://www.abmp.com/massage-and-bodywork-magazine/issues/autumn-2026/how-therapists-can-protect-themselves-from-sexual-assault | professional | 2026-12-10 |

## Findings

- NCBTMB Standard V: recognise your influential position and don't exploit it; limit transference and countertransference; avoid dual relationships that could impair judgement or exploit the client; respect the client's right to refuse any part of a session. [ncbtmb-standards-of-practice]
- NCBTMB Code XVI: respect the client's boundaries on privacy, disclosure, exposure, emotional expression and beliefs. [ncbtmb-code-of-ethics]
- Venting personal problems to a sympathetic client exploits the relationship: the client may feel they must take care of the therapist. Advising clients on personal problems is also out of scope. [abmp-power-differential-2018]
- Selling a product automatically creates a dual relationship. Never pressure a client to buy, never tell them they need something you sell, and avoid product talk in the treatment room. [abmp-power-differential-2018]
- Self-assertion sets a boundary in a neutral, non-defensive, descriptive tone that states what is and isn't OK (contrasted with attack or anger). For invasive personal questions: 'I like to keep my personal life separate from my work.' If the client keeps crossing after that, the remaining boundary is to stop seeing the client. [abmp-setting-boundaries-2022]
- Clients sometimes treat the therapist like a psychotherapist; well-trained therapists gently set a boundary and, when appropriate, refer to a psychotherapist. [abmp-setting-boundaries-2022]
- Limit self-disclosure, don't seek emotional support from clients, and keep separate personal and business social media accounts, with personal accounts limited to friends and family. [abmp-sexual-assault-2026]

## Proposed items

14 items. Existing items checked first to avoid near-duplicates.

```json
{
  "facts": [
    {
      "id": "NEW",
      "text": "Selling products to clients creates a dual relationship; never pressure a client to buy or tell them they need something you sell.",
      "sources": [
        {
          "id": "abmp-power-differential-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "text": "Self-assertion sets a boundary in a calm, neutral tone that names what is and isn't acceptable; if the client keeps crossing it, stop seeing that client.",
      "sources": [
        {
          "id": "abmp-setting-boundaries-2022"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "flashcards": [
    {
      "id": "NEW",
      "front": "Therapist is going through a hard time. Vent to a sympathetic regular client?",
      "back": "No. The client may feel they must care for you; get support outside the client relationship.",
      "sources": [
        {
          "id": "abmp-power-differential-2018"
        },
        {
          "id": "abmp-sexual-assault-2026"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Why is selling products to clients a boundary issue?",
      "back": "It creates a dual relationship and can exploit the power differential.",
      "sources": [
        {
          "id": "abmp-power-differential-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Self-assertion (boundary setting)?",
      "back": "A neutral, non-defensive statement of what is and isn't OK, without attack or anger.",
      "sources": [
        {
          "id": "abmp-setting-boundaries-2022"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Client asks an invasive personal question. Sample reply?",
      "back": "\"I like to keep my personal life separate from my work.\"",
      "sources": [
        {
          "id": "abmp-setting-boundaries-2022"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Client shares deep emotional struggles every session?",
      "back": "Listen without counselling, gently set a boundary, and refer to a psychotherapist when appropriate.",
      "sources": [
        {
          "id": "abmp-setting-boundaries-2022"
        },
        {
          "id": "abmp-power-differential-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Social media and clients?",
      "back": "Keep separate business and personal accounts; personal accounts for friends and family only.",
      "sources": [
        {
          "id": "abmp-sexual-assault-2026"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "questions": [
    {
      "id": "NEW",
      "stem": "A therapist going through a divorce finds that a regular client is a sympathetic listener. What is most appropriate?",
      "options": [
        "Keep the session focused on the client and seek support outside the client relationship",
        "Share the details, since the client asked how the therapist is doing",
        "Talk about it only if the session time is not shortened",
        "Share once, then ask the client for advice next session"
      ],
      "answer": 0,
      "explanation": "Using a client for emotional support exploits the relationship: the client may feel they need to take care of the therapist, when they are paying to be cared for.",
      "sources": [
        {
          "id": "abmp-power-differential-2018"
        },
        {
          "id": "abmp-sexual-assault-2026"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A therapist also sells supplements. During a massage the client mentions feeling tired. What should the therapist do?",
      "options": [
        "Keep the session on the massage and avoid promoting products",
        "Explain which supplement the client needs for energy",
        "Offer a discount if the client buys before leaving",
        "Add a free sample to encourage a later purchase"
      ],
      "answer": 0,
      "explanation": "Selling creates a dual relationship. ABMP advises never pressuring a client to buy, never telling them they need a product, and avoiding product talk in the treatment room. Recommending supplements for symptoms is also outside scope.",
      "sources": [
        {
          "id": "abmp-power-differential-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "While on the table, a client asks the therapist, \"So, are you seeing anyone?\" What is the best response?",
      "options": [
        "\"I like to keep my personal life separate from my work.\"",
        "Answer briefly to build rapport",
        "Say nothing and keep working",
        "End the session immediately"
      ],
      "answer": 0,
      "explanation": "A calm, neutral statement sets the boundary without insulting the client. Ending the session is for continued or sexual behaviour, not a first personal question.",
      "sources": [
        {
          "id": "abmp-setting-boundaries-2022"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "Which response is an example of self-assertion when a client tells an offensive joke?",
      "options": [
        "In a firm, neutral tone: \"That type of joke is inappropriate. Please stop.\"",
        "Raising your voice so the client knows you are angry",
        "Laughing it off to keep the mood light",
        "Making a sarcastic comment back"
      ],
      "answer": 0,
      "explanation": "Self-assertion is non-defensive and non-aggressive and states clearly what is not OK. Anger or attack escalates; ignoring it leaves the boundary unclear.",
      "sources": [
        {
          "id": "abmp-setting-boundaries-2022"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A client asks the therapist out to dinner at every session, even after the therapist has clearly declined and restated the boundary each time. What is the next step?",
      "options": [
        "Tell the client the therapist can no longer see them if it continues, and follow through",
        "Accept once so the client stops asking",
        "Keep declining politely at every session indefinitely",
        "Ask a coworker to take the client without explaining why"
      ],
      "answer": 0,
      "explanation": "When a client keeps crossing a stated boundary, the boundary that remains is to stop seeing that client.",
      "sources": [
        {
          "id": "abmp-setting-boundaries-2022"
        },
        {
          "id": "ncbtmb-standards-of-practice"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A new client sends a friend request to the therapist's personal social media account. What is the best practice?",
      "options": [
        "Keep the personal account for friends and family and point the client to the business page",
        "Accept it, since it helps retain the client",
        "Accept it but don't post about work",
        "Block the client and cancel future appointments"
      ],
      "answer": 0,
      "explanation": "Separate personal and business accounts help keep the relationship professional and avoid a dual relationship.",
      "sources": [
        {
          "id": "abmp-sexual-assault-2026"
        },
        {
          "id": "ncbtmb-standards-of-practice"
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

`perplexity_ask` answered all 19 questions of this run cold (options reordered, no keys given) on 2026-12-10. It matched the keyed answer on every question in this note (questions 8-13). No disagreements.
