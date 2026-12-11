# Postural assessment and common deviations (depth)

- Area: asmt
- Date: 2026-12-10
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add harder scenarios and edge cases)
- Question asked: perplexity_search (domains medlineplus.gov, ncbi.nlm.nih.gov, niams.nih.gov, abmp.com): 'kyphosis lordosis scoliosis postural vs structural forward head posture'; pages then opened with perplexity_context.

## Summary

The area already covers the plumb line, normal curves, hyper-kyphosis/lordosis, scoliosis planes, and upper/lower crossed syndromes. This note adds the four named non-structural sagittal postures (lordotic, kyphotic, flat-back, sway-back), how to tell flexible from structural faults, the 10-degree line between postural variation and scoliosis, and a scope-safe forward-bend scenario. It also proposes current sources to replace the archived StatPearls Kyphosis chapter (flagged by the reviewer). Nothing is state-specific.

Applied 2026-12-11 by the writer agent: 15 items added (asmt-f15 to asmt-q070, facts then flashcards then questions).

## Sources

All URLs opened with `perplexity_context` on 2026-12-10. One candidate dropped: an ABMP supervision PDF (404).

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| statpearls-kyphoscoliosis | Kyphoscoliosis (StatPearls, updated 2025-07-06) | StatPearls via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK562183/ | textbook | 2026-12-10 |
| pmc-nonstructural-posture-2018 | Non-structural misalignments of body posture in the sagittal plane (Czaprowski et al., Scoliosis Spinal Disord 2018) | PubMed Central | https://pmc.ncbi.nlm.nih.gov/articles/PMC5836359/ | professional | 2026-12-10 |
| ncbtmb-standards-of-practice | Standards of Practice (existing id) | NCBTMB | https://ncbtmb.org/standards-of-practice/ | professional | 2026-12-10 |

## Findings

- Postural faults are non-structural (flexible, correctable, from habit and muscle imbalance) or structural (bone or soft-tissue changes, less flexible, harder to correct). [pmc-nonstructural-posture-2018]
- Common non-structural sagittal postures: lordotic, kyphotic, flat-back, sway-back. [pmc-nonstructural-posture-2018]
- Lordotic: increased lumbar lordosis and anterior pelvic tilt; hips relatively flexed, knees may hyperextend. [pmc-nonstructural-posture-2018]
- Kyphotic: increased thoracic kyphosis, head and shoulders protracted; thoracic erector spinae, rhomboids and middle/lower trapezius lengthened. [pmc-nonstructural-posture-2018]
- Flat-back: flattened lumbar lordosis and lower thoracic kyphosis; pelvis neutral or less anteriorly tilted. [pmc-nonstructural-posture-2018]
- Sway-back: pelvis shifted forward of the head line, upper trunk back, longer thoracic kyphosis. [pmc-nonstructural-posture-2018]
- Active trunk extension flattens a non-structural kyphosis but not a structural one. [pmc-nonstructural-posture-2018]
- Adult scoliosis is a lateral curve over 10 degrees (Cobb); under 10 degrees is usually postural variation. The Adams forward bend test looks for a rib hump. [statpearls-kyphoscoliosis]
- Functional (reversible) causes of spinal curves include habitual poor posture and pain-driven muscle spasm. [statpearls-kyphoscoliosis]
- Therapists practise within their limitations, so a screening finding is recorded and referred, not diagnosed. [ncbtmb-standards-of-practice]

## Proposed items

15 items. Existing asmt posture items (c004 to c037, q003, q021 to q032) checked first to avoid near-duplicates.

```json
{
  "facts": [
    {
      "id": "NEW",
      "text": "Non-structural (functional) postural faults are flexible and usually reversible; structural deformities involve changes in bone or soft tissue and correct poorly.",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        },
        {
          "id": "statpearls-kyphoscoliosis"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "text": "The four common non-structural sagittal postures are lordotic, kyphotic, flat-back and sway-back.",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "flashcards": [
    {
      "id": "NEW",
      "front": "Flat-back posture?",
      "back": "Flattened lumbar curve (and lower thoracic curve); pelvis neutral or tilted less anteriorly",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Sway-back posture?",
      "back": "Pelvis shifted forward, upper trunk leaning back, long thoracic curve reaching into the upper lumbar spine",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Lordotic posture: pelvis and knees?",
      "back": "Increased anterior pelvic tilt; knees often hyperextended",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Kyphotic posture: head and shoulders?",
      "back": "Head pushed forward (protracted), shoulders and scapulae protracted",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Kyphotic posture: which back muscles are lengthened?",
      "back": "Thoracic erector spinae, rhomboids, middle and lower trapezius",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Lateral spinal deviation under 10 degrees?",
      "back": "Usually postural variation, not true scoliosis (scoliosis is over 10 degrees Cobb angle)",
      "sources": [
        {
          "id": "statpearls-kyphoscoliosis"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "front": "Two functional (reversible) causes of a spinal curve?",
      "back": "Habitual poor posture and pain-driven muscle spasm",
      "sources": [
        {
          "id": "statpearls-kyphoscoliosis"
        }
      ],
      "status": "draft",
      "author": "claude"
    }
  ],
  "questions": [
    {
      "id": "NEW",
      "stem": "A client's pelvis sits forward of the plumb line while the upper trunk leans back behind it. This posture is best described as:",
      "options": [
        "Sway-back",
        "Flat-back",
        "Lordotic",
        "Kyphotic"
      ],
      "answer": 0,
      "explanation": "Sway-back posture shifts the pelvis forward and the upper trunk back, with a long thoracic curve.",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A client stands with a flattened low back curve and the pelvis close to neutral. Which posture does this describe?",
      "options": [
        "Flat-back",
        "Sway-back",
        "Lordotic",
        "Upper crossed"
      ],
      "answer": 0,
      "explanation": "Flat-back posture flattens the lumbar lordosis; the pelvis stays neutral or tilts less anteriorly.",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "A client has an exaggerated lumbar curve. Which other finding usually goes with it in a lordotic posture?",
      "options": [
        "Increased anterior pelvic tilt",
        "Posterior pelvic tilt",
        "Flattened thoracic curve",
        "Knees held in flexion"
      ],
      "answer": 0,
      "explanation": "Lordotic posture pairs increased lumbar lordosis with increased anterior pelvic tilt; the knees may hyperextend.",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "During postural observation, a client's rounded upper back flattens when they actively extend the trunk. This most suggests:",
      "options": [
        "A flexible, non-structural posture",
        "A rigid structural deformity",
        "Scoliosis",
        "A fracture"
      ],
      "answer": 0,
      "explanation": "Non-structural faults are flexible and correct with active movement; structural deformities correct poorly.",
      "sources": [
        {
          "id": "pmc-nonstructural-posture-2018"
        }
      ],
      "status": "draft",
      "author": "claude"
    },
    {
      "id": "NEW",
      "stem": "When a teenage client bends forward, the therapist notices one side of the rib cage sits higher than the other. What should the therapist do?",
      "options": [
        "Note the finding and suggest the client see a physician for evaluation",
        "Tell the client they have scoliosis",
        "Apply deep pressure to level the ribs",
        "Ignore it because teens grow out of it"
      ],
      "answer": 0,
      "explanation": "A rib hump on forward bending is a scoliosis screening sign. Diagnosis is outside massage scope, so record it and refer.",
      "sources": [
        {
          "id": "statpearls-kyphoscoliosis"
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
      "stem": "A client in acute low back pain stands leaning to one side. Which cause of this curve is most likely to resolve?",
      "options": [
        "Pain-driven muscle spasm",
        "Congenital vertebral malformation",
        "Idiopathic structural scoliosis",
        "Scheuermann kyphosis"
      ],
      "answer": 0,
      "explanation": "Muscle spasm is a functional, reversible cause of spinal deviation; the others are structural.",
      "sources": [
        {
          "id": "statpearls-kyphoscoliosis"
        },
        {
          "id": "pmc-nonstructural-posture-2018"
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
| asmt-c034, asmt-q029 | Cite `statpearls-kyphosis`, which the reviewer flagged as archived | Add `pmc-nonstructural-posture-2018` (flexible vs rigid, corrects with active extension). The 'straightens lying supine' detail is not in the replacement sources; reword to 'flexible and corrects with movement' or keep the old citation until another current source is found | pmc-nonstructural-posture-2018 |
| other items citing `statpearls-kyphosis` | Same flag | Use `statpearls-kyphoscoliosis` for definitions (kyphosis/lordosis sagittal, scoliosis coronal) or `statpearls-vertebral-column` | statpearls-kyphoscoliosis |

Cross-check: `perplexity_ask` answered all 18 questions in this batch cold (options shuffled); it matched the key on 18/18. It flagged only the ROM 'strong and painful' item as slightly non-specific, which the stem's 'most suggests' already allows.
