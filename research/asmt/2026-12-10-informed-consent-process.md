# Informed consent before and during treatment (depth)

- Area: asmt
- Date: 2026-12-10
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add harder scenarios and edge cases)
- Question asked: perplexity_search (domains abmp.com, amtamassage.org, ncbtmb.org, fsmtb.org): 'massage informed consent ongoing consent during session draping sensitive areas breast gluteal written consent'; pages opened with perplexity_context.

## Summary

Applied 2026-12-10 by the writer agent: 14 items added (asmt-f09..f11, asmt-c056..c060, asmt-q052..q057) plus study-note topic asmt-t10.

The area already covers the basics (competent and voluntary, minors, stopping mid-session, what the discussion includes), so this note adds consent as an ongoing process: consent to the session plan, renewing it when the plan changes, sensitive areas (gluteals, abdomen, upper chest, inner thigh) and the NCBTMB written-consent rule for therapeutic breast massage. State-specific: breast massage is prohibited by law or professional guidelines in many US states; where allowed, written consent is required. Exact draping distances (2 inches above the pubic bone, 2 to 3 inches from the genitals) are professional guidance, not a national rule.

## Sources

All URLs opened with `perplexity_context` on 2026-12-10 and checked against the findings below. None dropped.

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| abmp-informed-consent | Informed Consent (Massage & Bodywork, Jan/Feb 2014) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/januaryfebruary-2014/informed-consent | professional | 2026-12-10 |
| abmp-code-of-ethics | ABMP's Code of Ethics for Massage Therapists | ABMP | https://www.abmp.com/abmp-s-code-of-ethics-for-massage-therapists | professional | 2026-12-10 |
| ncbtmb-code-of-ethics | Code of Ethics | NCBTMB | https://ncbtmb.org/code-of-ethics/ | professional | 2026-12-10 |
| ncbtmb-standards-of-practice | Standards of Practice | NCBTMB | https://ncbtmb.org/standards-of-practice/ | professional | 2026-12-10 |
| abmp-sexual-misconduct-2017 | Massage Therapy and Sexual Misconduct (Massage & Bodywork, Sep/Oct 2017) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/septemberoctober-2017/massage-therapy-and-sexual-misconduct | professional | 2026-12-10 |
| amta-appropriate-guidelines | Educating Massage Clients: What's Appropriate and What's Not | AMTA | https://www.amtamassage.org/publications/massage-today/appropriate-guidelines-massage/ | professional | 2026-12-10 |
| abmp-sexual-assault-2026 | How Therapists Can Protect Themselves from Sexual Assault (Massage & Bodywork, Autumn 2026) | ABMP / Massage Ethics Council | https://www.abmp.com/massage-and-bodywork-magazine/issues/autumn-2026/how-therapists-can-protect-themselves-from-sexual-assault | professional | 2026-12-10 |

## Findings

- NCBTMB Code X: obtain and record the client's (or advocate's) informed consent before treatment; it may be written or verbal. Code XI: the client may refuse, modify or end treatment regardless of prior consent. [ncbtmb-code-of-ethics]
- ABMP Code 6: consent is to the session plan; fully inform clients of choices and disclose policies and limitations; respect the right to decline, modify or stop regardless of earlier consent. [abmp-code-of-ethics]
- Consent is obtained at the first intake, before massage; the written consent also covers business policies (fees, late/no-show, draping, sanitation, client conduct). Valid consent needs a competent client and voluntary agreement. [abmp-informed-consent]
- NCBTMB Standard III(b): for minors and clients unable to give informed consent, get prior written permission from a legal guardian. [ncbtmb-standards-of-practice]
- NCBTMB Standard VI(h): therapeutic breast massage only if it is in the plan of care, with informed voluntary written consent, and only where state law permits. Similar rules apply to work inside the ear or nasal passages (VI(e)). Genitals are never touched (VI(d)). [ncbtmb-standards-of-practice]
- Draping: the buttocks may be undraped only with explicit permission, usually one side at a time; the drape is lowered above the breast line for upper pectoral work only with permission; for abdominal work explain the reason and get permission first, keeping hands at least 2 inches above the pubic bone. [abmp-sexual-misconduct-2017]
- AMTA: the client is always in charge; check in about pressure. Breast massage is off limits in most of the US and needs written consent where legal; inner-thigh work only for an injury the client has explicitly agreed to have treated. [amta-appropriate-guidelines]
- Get specific informed consent before working in a potentially sensitive area (near breasts, groin, upper thigh, gluteals). [abmp-sexual-assault-2026]

## Proposed items

14 items. Existing items checked first to avoid near-duplicates.

```json
{
  "facts": [
    {
      "id": "NEW",
      "text": "Informed consent may be verbal or written but must be recorded, and it covers the session plan: when the plan changes, get consent for the change.",
      "sources": [
        {
          "id": "ncbtmb-code-of-ethics"
        },
        {
          "id": "abmp-code-of-ethics"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "text": "Under NCBTMB standards, therapeutic breast massage requires a plan of care, written informed consent, and a state law that permits it.",
      "sources": [
        {
          "id": "ncbtmb-standards-of-practice"
        },
        {
          "id": "amta-appropriate-guidelines"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "text": "Get specific permission before working near sensitive areas such as the gluteals, abdomen, upper chest or inner thigh, even if the client agreed to a full-body massage.",
      "sources": [
        {
          "id": "abmp-sexual-misconduct-2017"
        },
        {
          "id": "abmp-sexual-assault-2026"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "flashcards": [
    {
      "id": "NEW",
      "front": "Must informed consent be written?",
      "back": "No. NCBTMB allows written or verbal consent, but it must be recorded.",
      "sources": [
        {
          "id": "ncbtmb-code-of-ethics"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Three NCBTMB conditions for therapeutic breast massage?",
      "back": "In the plan of care; informed voluntary written consent; permitted by state law.",
      "sources": [
        {
          "id": "ncbtmb-standards-of-practice"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Undraping the gluteals?",
      "back": "Only with the client's explicit permission, usually one side at a time.",
      "sources": [
        {
          "id": "abmp-sexual-misconduct-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Abdominal massage: what first?",
      "back": "Explain the reason and get permission; keep hands at least 2 inches above the pubic bone.",
      "sources": [
        {
          "id": "abmp-sexual-misconduct-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Consent is given to what?",
      "back": "The session plan. A new technique or area means new consent.",
      "sources": [
        {
          "id": "abmp-code-of-ethics"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "questions": [
    {
      "id": "NEW",
      "stem": "Midway through a full-body session, the therapist thinks the client's hip pain would respond to gluteal work that wasn't discussed at intake. What should the therapist do?",
      "options": [
        "Explain the reason and ask permission before working there",
        "Proceed, since the client agreed to a full-body massage",
        "Work through the drape without mentioning it",
        "Undrape both gluteals to assess the area first"
      ],
      "answer": 0,
      "explanation": "Consent covers the session plan, and the gluteals are a sensitive area. Undraping requires explicit permission, usually one side at a time.",
      "sources": [
        {
          "id": "abmp-code-of-ethics"
        },
        {
          "id": "abmp-sexual-misconduct-2017"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "Under NCBTMB standards, which is required before a therapist provides therapeutic breast massage?",
      "options": [
        "It is in the plan of care, the client gives written informed consent, and state law permits it",
        "The client gives verbal permission at the start of the session",
        "A physician has diagnosed a breast condition",
        "The client's partner is present in the room"
      ],
      "answer": 0,
      "explanation": "NCBTMB Standard VI(h) requires all three: plan of care, informed voluntary written consent, and permission under state law. Many US states prohibit breast massage.",
      "sources": [
        {
          "id": "ncbtmb-standards-of-practice"
        },
        {
          "id": "amta-appropriate-guidelines"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A therapist wants to try a technique with a returning client that they have never used with this client before. What should happen first?",
      "options": [
        "Describe the technique and what to expect, and get the client's consent",
        "Use it briefly and ask afterward whether the client liked it",
        "Nothing new is needed; consent was given at the first visit",
        "Have the client sign a waiver releasing the therapist from liability"
      ],
      "answer": 0,
      "explanation": "Consent is to the session plan. Clients must be fully informed of choices about their care before a change, not after it.",
      "sources": [
        {
          "id": "abmp-code-of-ethics"
        },
        {
          "id": "abmp-informed-consent"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "Which statement best describes informed consent in massage therapy?",
      "options": [
        "An ongoing process that is renewed when the plan changes and can be withdrawn at any time",
        "A one-time signature that stays valid for a year",
        "An agreement given only after the first session is complete",
        "A form that, once signed, the client cannot change"
      ],
      "answer": 0,
      "explanation": "Consent is obtained before treatment, updated as the plan changes, and the client may refuse, modify or stop treatment regardless of prior consent.",
      "sources": [
        {
          "id": "ncbtmb-code-of-ethics"
        },
        {
          "id": "abmp-code-of-ethics"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A client agreed to abdominal massage, but when the therapist approaches the abdomen the client tenses and holds their breath. What should the therapist do?",
      "options": [
        "Pause, check in, and skip the area if the client prefers",
        "Continue, since consent was already given",
        "Use deeper pressure to help the muscles relax",
        "Finish quickly to limit the client's discomfort"
      ],
      "answer": 0,
      "explanation": "The client is always in charge and may withdraw consent at any point. Checking in respects their right to modify or stop the session.",
      "sources": [
        {
          "id": "amta-appropriate-guidelines"
        },
        {
          "id": "abmp-code-of-ethics"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "An adult client with advanced dementia arrives with a caregiver who is their legal guardian. Who should give informed consent?",
      "options": [
        "The legal guardian, in writing, before the session",
        "The client alone, since they are an adult",
        "The therapist, based on professional judgment",
        "Any family member who is present"
      ],
      "answer": 0,
      "explanation": "Valid consent requires a competent client. For clients unable to give informed consent, NCBTMB requires prior written permission from a legal guardian.",
      "sources": [
        {
          "id": "ncbtmb-standards-of-practice"
        },
        {
          "id": "abmp-informed-consent"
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

`perplexity_ask` answered all 19 questions of this run cold (options reordered, no keys given) on 2026-12-10. It matched the keyed answer on every question in this note (questions 14-19). No disagreements.
