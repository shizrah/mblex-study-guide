# Active, passive and resisted range-of-motion testing (depth)

- Area: asmt
- Date: 2026-12-10
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add harder scenarios and edge cases)
- Question asked: perplexity_search (domains abmp.com, ncbi.nlm.nih.gov, amtamassage.org): 'active passive resisted range of motion testing end feel contractile inert tissue Cyriax massage assessment'; pages then opened with perplexity_context.

## Summary

The area already covers what active, passive and resisted ROM show, three end feels and HOPRS. This note adds how to read resisted test results (strong/weak, painful/painless), the remaining abnormal end feels (springy block, spasm) and capsular end feel, the pain pattern of a muscle strain with passive shortening and stretching, and referral scenarios. The resisted-test table comes from the Cyriax selective tension method as cited in a PT case report; its diagnostic accuracy is debated, so items say 'suggests' and send serious findings to referral. Massage therapists assess, they do not diagnose.

Applied 2026-12-11 by the writer agent: 17 items added (asmt-f17 to asmt-q076, facts then flashcards then questions).

## Sources

All URLs opened with `perplexity_context` on 2026-12-10. None dropped.

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| abmp-freedom-in-motion-2021 | Freedom in Motion (existing id) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/novemberdecember-2021/freedom-motion-reviving-use-joint-movement-techniques | professional | 2026-12-10 |
| abmp-assessment-biomechanics-2019 | Understanding Assessment Biomechanics (existing id) | Whitney Lowe, ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/novemberdecember-2019/understanding-assessment-biomechanics | professional | 2026-12-10 |
| pmc-shoulder-stiffness-2015 | Physiotherapy assessment of shoulder stiffness and how it influences management (Walton & Russell, Shoulder Elbow 2015) | PubMed Central | https://pmc.ncbi.nlm.nih.gov/articles/PMC4935159/ | professional | 2026-12-10 |
| pmc-cervical-shoulder-impingement-2016 | Cervical contribution to functional shoulder impingement: two case reports (Pheasant, Int J Sports Phys Ther 2016), Table 1 | PubMed Central | https://pmc.ncbi.nlm.nih.gov/articles/PMC5095950/ | professional | 2026-12-10 |
| ncbtmb-standards-of-practice | Standards of Practice (existing id) | NCBTMB | https://ncbtmb.org/standards-of-practice/ | professional | 2026-12-10 |

## Findings

- Passive ROM, with the client relaxed, shows inert tissue (ligaments, capsule) without contraction masking it; active ROM shows functional range; resisted shows strength. Ask the client to say when end range is reached. [abmp-freedom-in-motion-2021]
- Resisted isometric results (Cyriax): strong and painless, no contractile lesion; strong and painful, minor muscle or tendon lesion; weak and painless, possible complete rupture or nerve involvement; weak and painful, severe lesion or fracture with pain inhibition. [pmc-cervical-shoulder-impingement-2016]
- Normal end feels: soft tissue approximation (soft), capsular (firm), bone to bone (hard, e.g. elbow extension). Abnormal: empty (pain, no resistance), springy block (rebound; loose body), spasm (sudden hard stop). [pmc-shoulder-stiffness-2015]
- Comparing symptoms on active and passive movement helps tell contractile from non-contractile tissue. [pmc-shoulder-stiffness-2015]
- In a muscle strain, active shortening and manual resistance reproduce pain; passive shortening eases it; passive lengthening increases it toward end range. [abmp-assessment-biomechanics-2019]
- Therapists work within their limitations; findings that suggest serious injury are referred. [ncbtmb-standards-of-practice]

## Proposed items

17 items. Existing asmt items c045 to c053 and q039 to q044 checked first; empty end feel and the basic active/passive/resisted definitions are not repeated.

```json
{
  "facts": [
    {
      "id": "NEW",
      "text": "Resisted isometric testing: strong and painless means the contractile unit is likely fine; strong and painful suggests a minor muscle or tendon lesion; weak findings may mean serious injury or nerve involvement and call for referral.",
      "sources": [
        {
          "id": "pmc-cervical-shoulder-impingement-2016"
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
      "text": "Normal end feels are soft (tissue approximation), firm (capsule or ligament) and hard (bone to bone); abnormal ones include empty, springy block and spasm.",
      "sources": [
        {
          "id": "pmc-shoulder-stiffness-2015"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "flashcards": [
    {
      "id": "NEW",
      "front": "Why does passive ROM reveal inert tissue?",
      "back": "The client's muscles are relaxed, so ligaments and capsule aren't masked by contraction",
      "sources": [
        {
          "id": "abmp-freedom-in-motion-2021"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Active ROM mainly shows?",
      "back": "The client's functional range: how far they can move compared with a healthy joint",
      "sources": [
        {
          "id": "abmp-freedom-in-motion-2021"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Resisted test strong and painful suggests?",
      "back": "A minor lesion of muscle or tendon (contractile tissue)",
      "sources": [
        {
          "id": "pmc-cervical-shoulder-impingement-2016"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Resisted test weak and painless suggests?",
      "back": "Possible complete muscle or tendon rupture, or nerve involvement; refer",
      "sources": [
        {
          "id": "pmc-cervical-shoulder-impingement-2016"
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
      "front": "Resisted test weak and painful suggests?",
      "back": "A severe soft tissue lesion or possible fracture; refer",
      "sources": [
        {
          "id": "pmc-cervical-shoulder-impingement-2016"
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
      "front": "Firm (capsular) end feel?",
      "back": "A fairly hard stop from capsule or ligament tension; normal at many joints",
      "sources": [
        {
          "id": "pmc-shoulder-stiffness-2015"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Springy block end feel?",
      "back": "A rebound at end range; abnormal, can mean a loose body in the joint",
      "sources": [
        {
          "id": "pmc-shoulder-stiffness-2015"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Spasm end feel?",
      "back": "A sudden hard stop from muscle guarding; abnormal",
      "sources": [
        {
          "id": "pmc-shoulder-stiffness-2015"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Muscle strain: passive shortening vs passive stretch?",
      "back": "Passive shortening eases pain; passive stretch increases it toward end range",
      "sources": [
        {
          "id": "abmp-assessment-biomechanics-2019"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "questions": [
    {
      "id": "NEW",
      "stem": "During resisted testing of the elbow flexors, the client is strong but feels pain. This most suggests:",
      "options": [
        "A minor muscle or tendon problem",
        "A complete tendon rupture",
        "A ligament sprain only",
        "A normal finding"
      ],
      "answer": 0,
      "explanation": "Strong and painful on resisted testing points to a minor lesion of the contractile unit.",
      "sources": [
        {
          "id": "pmc-cervical-shoulder-impingement-2016"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "After a fall, a client cannot hold against light resistance in shoulder abduction, and it doesn't hurt. What should the therapist do?",
      "options": [
        "Refer the client for medical evaluation before working the area",
        "Massage deeply to restore strength",
        "Stretch the shoulder to full range",
        "Repeat the test with more force"
      ],
      "answer": 0,
      "explanation": "Weak and painless can mean a rupture or nerve involvement. Diagnosis is out of scope, so refer.",
      "sources": [
        {
          "id": "pmc-cervical-shoulder-impingement-2016"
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
      "stem": "Why does passive range of motion give the clearest picture of ligaments and joint capsule?",
      "options": [
        "The client's muscles are relaxed, so contraction doesn't mask the inert tissue",
        "The client does all the work",
        "It loads the muscle maximally",
        "It tests muscle strength"
      ],
      "answer": 0,
      "explanation": "With contractile tissue relaxed, the quality of inert tissue is easier to feel.",
      "sources": [
        {
          "id": "abmp-freedom-in-motion-2021"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A client with a suspected hamstring strain lies prone while the therapist passively bends the knee (shortening the hamstrings). What is the expected response?",
      "options": [
        "Pain decreases",
        "Pain sharply increases",
        "The leg feels weak",
        "A springy block is felt"
      ],
      "answer": 0,
      "explanation": "Passive shortening removes tension from a strained muscle, so pain eases; passive stretching increases it.",
      "sources": [
        {
          "id": "abmp-assessment-biomechanics-2019"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "At the end of passive knee extension, the therapist feels a rebound rather than a clean stop. This end feel is called:",
      "options": [
        "Springy block",
        "Soft tissue approximation",
        "Bone to bone",
        "Capsular"
      ],
      "answer": 0,
      "explanation": "A springy block is an abnormal rebound at end range, often from a loose body; the others are normal end feels.",
      "sources": [
        {
          "id": "pmc-shoulder-stiffness-2015"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "While testing range of motion, the therapist feels a sudden hard stop well before normal end range as the client's muscles guard. This end feel is:",
      "options": [
        "Spasm",
        "Capsular",
        "Soft tissue approximation",
        "Bone to bone"
      ],
      "answer": 0,
      "explanation": "A spasm end feel is a sudden hard stop from muscle guarding; it is abnormal.",
      "sources": [
        {
          "id": "pmc-shoulder-stiffness-2015"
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
| asmt-c052, asmt-q044 | Cite `physiopedia-end-feel` (a wiki-style site) | Add `pmc-shoulder-stiffness-2015` (Table 7: empty end feel, no resistance due to severe pain) as a second, peer-reviewed source | pmc-shoulder-stiffness-2015 |

Cross-check: `perplexity_ask` answered all 18 questions in this batch cold (options shuffled); it matched the key on 18/18. It flagged only the ROM 'strong and painful' item as slightly non-specific, which the stem's 'most suggests' already allows.
