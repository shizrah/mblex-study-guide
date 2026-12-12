# Palpation findings and what they suggest (depth)

- Area: asmt
- Date: 2026-12-11
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add how to palpate and how to read temperature, hydration and edema findings)
- Question asked: perplexity_search (domains abmp.com, amtamassage.org, ncbi.nlm.nih.gov, medlineplus.gov): 'massage therapist palpation assessment tissue texture temperature tone findings when to refer warm swollen calf pulsating mass'; pages then opened with perplexity_context.

## Summary

The area already has the four tissue qualities (texture, tone, temperature, hydration), that palpation findings go in the Objective section, a hot swollen sprained ankle, and a warm red swollen calf (possible DVT). This note adds the two objectives of muscle palpation and how to find a muscle (contract it, add resistance), what cool versus warm tissue suggests, how dehydrated tissue feels, pitting versus nonpitting edema and how to record it, and referral for undiagnosed persistent edema. Sources are a massage educator (AMTA), ABMP articles and the Open RN nursing textbook (CC BY 4.0) on NCBI Bookshelf. Items say "suggests" because palpation alone does not diagnose.

Applied 2026-12-12 by the writer agent: 14 items (asmt-f21 to asmt-q088).

## Sources

All URLs opened with `perplexity_context` on 2026-12-11. None dropped.

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| amta-effective-palpation | Effective Palpation (Joseph E. Muscolino) | AMTA, Massage Therapy Journal | https://www.amtamassage.org/publications/massage-therapy-journal/effective-palpation/ | professional | 2026-12-11 |
| abmp-many-eyes-2019 | The Many Eyes of a Massage Therapist (Cynthia Williams) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/novemberdecember-2019/the-many-eyes-of-a-massage-therapist | professional | 2026-12-11 |
| openrn-nursing-skills-integumentary | Nursing Skills 2e, Chapter 14 Integumentary Assessment (Open RN, CC BY 4.0) | Open RN via NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK596743/ | textbook | 2026-12-11 |
| abmp-lymphatic-function-2016 | Massage for Lymphatic Function (existing id) | Sandy Fritz, ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/januaryfebruary-2016/massage-lymphatic-function-can-it-be-justified | professional | 2026-12-11 |
| abmp-superior-outcomes-2025 | Superior Outcomes (existing id) | Whitney Lowe, ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/winter-2025/superior-outcomes | professional | 2026-12-11 |

## Findings

- Muscle palpation has two objectives: first locate the target muscle, then assess its health (tone, texture, tenderness, inflammation, trigger points, fascial adhesions). [amta-effective-palpation]
- To find a muscle, know its attachments and actions, ask the client to do an action that contracts it (ideally in isolation) so it hardens, and add resistance if the contraction can't be felt; don't cross a joint you don't need to. Example: abduct the arm to feel the deltoid. [amta-effective-palpation]
- Temperature: cooler tissue suggests reduced circulation; warmer tissue suggests inflammation. Cool hands and feet can come from decreased perfusion; a localised warm area can mean local inflammation or infection. [abmp-many-eyes-2019, openrn-nursing-skills-integumentary]
- Hydration: dehydrated tissue feels stuck and hard rather than full and plump and doesn't yield easily to pressure. [abmp-many-eyes-2019]
- Palpation targets include hypertonicity or spasm, temperature differences (warmth can indicate inflammation), swelling (edema) and trigger points. [abmp-superior-outcomes-2025]
- Edema: press on the swollen skin, ideally over bone such as the tibia. If an indentation remains it is pitting edema; if not, nonpitting. Record the depth and how long the skin takes to rebound. [openrn-nursing-skills-integumentary]
- If an area is swollen, hot, red and painful, refer the client to a medical professional; undiagnosed persistent edema should also prompt referral. [abmp-lymphatic-function-2016]

## Proposed items

14 items. Existing asmt items q037, q038, q060, c008, c044 checked first; the four tissue qualities, objective vs subjective, the hot sprained ankle and the DVT-type calf are not repeated.

```json
{
  "facts": [
    {"id": "NEW", "text": "Muscle palpation has two goals: first locate the target muscle, then assess its health (tone, texture, tenderness, trigger points, adhesions).", "sources": [{"id": "amta-effective-palpation"}], "status": "draft", "author": "claude"}
  ],
  "flashcards": [
    {"id": "NEW", "front": "How do you make a target muscle easier to palpate?", "back": "Have the client do an action that contracts it so it hardens; add resistance if you still can't feel it.", "sources": [{"id": "amta-effective-palpation"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Cool tissue on palpation suggests?", "back": "Reduced circulation.", "sources": [{"id": "abmp-many-eyes-2019"}, {"id": "openrn-nursing-skills-integumentary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "A localised warm area on palpation suggests?", "back": "Inflammation (or infection) in that area.", "sources": [{"id": "abmp-many-eyes-2019"}, {"id": "openrn-nursing-skills-integumentary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "How does dehydrated tissue feel?", "back": "Stuck and hard rather than full and plump; it doesn't yield easily to pressure.", "sources": [{"id": "abmp-many-eyes-2019"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Pitting vs nonpitting edema?", "back": "Press swollen skin (ideally over bone): a dent that stays is pitting; no dent is nonpitting.", "sources": [{"id": "openrn-nursing-skills-integumentary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "What to record about pitting edema?", "back": "How deep the dent is and how long the skin takes to rebound.", "sources": [{"id": "openrn-nursing-skills-integumentary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Swelling with no known cause that has lasted weeks?", "back": "Refer the client to a medical professional before working the area.", "sources": [{"id": "abmp-lymphatic-function-2016"}], "status": "draft", "author": "claude"}
  ],
  "questions": [
    {"id": "NEW", "stem": "While palpating a client's low back, the therapist finds one small area noticeably warmer than the tissue around it. This most suggests:", "options": ["Local inflammation", "Reduced circulation", "Dehydrated tissue", "Normal resting muscle tone"], "answer": 0, "explanation": "A localised warm area points to inflammation (or infection). Cooler tissue, not warmer, suggests reduced circulation.", "sources": [{"id": "abmp-many-eyes-2019"}, {"id": "openrn-nursing-skills-integumentary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A client's feet feel noticeably cool compared with the rest of the legs. This finding most suggests:", "options": ["Reduced circulation to the feet", "Acute inflammation in the feet", "A trigger point in the calf", "Overhydrated tissue"], "answer": 0, "explanation": "Cool extremities suggest decreased blood flow (perfusion). Warmth, not coolness, suggests inflammation.", "sources": [{"id": "abmp-many-eyes-2019"}, {"id": "openrn-nursing-skills-integumentary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A therapist can't clearly feel the borders of a client's deltoid. What is the best way to locate it?", "options": ["Ask the client to abduct the arm, adding gentle resistance if needed", "Press deeper until bone is felt", "Have the client relax completely while the therapist stretches the arm", "Apply tapotement until the muscle twitches"], "answer": 0, "explanation": "Asking the client to do the muscle's action makes it contract and harden so it stands out; resistance makes the contraction stronger if needed. Abduction is a main action of the deltoid.", "sources": [{"id": "amta-effective-palpation"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A client's ankles have been swollen for several weeks. They don't know why and haven't seen a doctor. What should the therapist do?", "options": ["Refer the client to a physician before working on the swelling", "Use lymphatic drainage strokes to reduce the swelling", "Apply deep friction to break up the fluid", "Apply heat to the ankles before massage"], "answer": 0, "explanation": "Undiagnosed persistent edema can have a serious cause and should prompt a referral before the area is treated.", "sources": [{"id": "abmp-lymphatic-function-2016"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "Pressing on a client's swollen shin leaves a dent that slowly fills back in. How should the therapist describe this finding?", "options": ["Pitting edema, recorded with its depth and rebound time", "Nonpitting edema, recorded with the client's pain rating", "Hypertonicity, recorded as a subjective finding", "A trigger point, recorded with its referral pattern"], "answer": 0, "explanation": "An indentation that stays after pressure is pitting edema. It is an objective finding; note how deep the dent is and how long the skin takes to rebound.", "sources": [{"id": "openrn-nursing-skills-integumentary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A client's hamstrings feel stuck and hard and do not yield to pressure the way plump, healthy tissue does. This most suggests the tissue is:", "options": ["Dehydrated", "Inflamed", "Overly lax", "Normal for the area"], "answer": 0, "explanation": "Dehydrated tissue feels stuck and hard and resists pressure, rather than feeling full and plump.", "sources": [{"id": "abmp-many-eyes-2019"}], "status": "draft", "author": "claude"}
  ]
}
```

## Corrections to existing items

None found.

## Cross-check

`perplexity_ask` answered the 19 questions of this batch cold (options shuffled) and matched the key on 18/19; all 6 questions in this note matched. The one disagreement was in the dual-relationships note (wording fixed there).

## Follow-up topics

- Endangerment sites and palpable pulses (check existing asmt/prac items first).
