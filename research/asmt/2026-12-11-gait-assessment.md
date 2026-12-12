# Gait observation: abnormal gait patterns and when to refer (depth)

- Area: asmt
- Date: 2026-12-11
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add gait patterns, safety and referral scenarios)
- Question asked: perplexity_search (domains ncbi.nlm.nih.gov, medlineplus.gov): 'abnormal gait patterns steppage gait foot drop circumduction hemiplegic shuffling Parkinsonian waddling ataxic gait examination'; pages then opened with perplexity_context.

## Summary

The area already covers the gait cycle (stance/swing, heel strike, toe-off), antalgic and Trendelenburg gait, and viewing from front, back and side. This note adds the other named gait patterns an MBLEx candidate is expected to recognise (steppage, festinating/shuffling, hemiparetic, ataxic, waddling, scissors), what else to watch besides the legs, fall risk, and the red flag of a new foot drop or loss of coordination. Items ask what a pattern "most suggests" and send new or changing findings to a physician; the therapist recognises and adapts, it does not diagnose.

Applied 2026-12-12 by the writer agent: 16 items (asmt-f19 to asmt-q082). Clinical Methods (NBK391) could not be reopened (NCBI blocked the fetch), so its citations were dropped; card and question wording was trimmed to what StatPearls and MedlinePlus support (no stooped posture, flexed arm, lordosis or adductor claims).

## Sources

All URLs opened with `perplexity_context` on 2026-12-11. None dropped.

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| statpearls-gait-disturbances | Gait Disturbances (Rissardo & Lui, updated 2026) | StatPearls / NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK560610/ | professional | 2026-12-11 |
| clinical-methods-motor-gait | The Motor System and Gait (Stern & Bernick), Clinical Methods 3rd ed., ch. 68 | NCBI Bookshelf | https://www.ncbi.nlm.nih.gov/books/NBK391/ | professional | 2026-12-11 |
| medlineplus-walking-abnormalities | Walking abnormalities | MedlinePlus (NLM) | https://medlineplus.gov/ency/article/003199.htm | professional | 2026-12-11 |
| abmp-superior-outcomes-2025 | Superior Outcomes (existing id) | Whitney Lowe, ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/winter-2025/superior-outcomes | professional | 2026-12-11 |

## Findings

- Impaired gait is one of the leading causes of falls in older adults; fall risk should be considered whenever gait is abnormal. [statpearls-gait-disturbances]
- Steppage gait: foot drop from weak ankle dorsiflexors; the person lifts the leg high to clear the toes, and the toes touch down first (a flopping sound). [statpearls-gait-disturbances, clinical-methods-motor-gait, medlineplus-walking-abnormalities]
- Festinating (shuffling) gait: stooped posture, hips and knees slightly flexed, short quick shuffling steps that tend to speed up, little or no arm swing, turning in several small steps; classic in Parkinson disease. [statpearls-gait-disturbances, clinical-methods-motor-gait]
- Hemiparetic gait: the stiff leg is swung outward in an arc (circumduction) and the arm is held flexed against the side without swinging; common after stroke. [statpearls-gait-disturbances, clinical-methods-motor-gait]
- Ataxic gait: broad based, unsteady, staggering; cannot walk heel to toe (tandem); usually cerebellar. [statpearls-gait-disturbances, clinical-methods-motor-gait]
- Waddling gait: weakness of the pelvic girdle (proximal) muscles; the trunk sways side to side with marked lumbar lordosis, like a bilateral Trendelenburg. [statpearls-gait-disturbances, clinical-methods-motor-gait]
- Scissors gait: with spasticity of both legs (strong adductors), the knees cross in front of each other with each step. [clinical-methods-motor-gait, medlineplus-walking-abnormalities]
- When watching gait, look at the whole person: posture, arm swing (present and symmetric?), step length and speed, base width, and turning. [clinical-methods-motor-gait]
- A sudden, severe or progressive neurological deficit such as a new foot drop or loss of coordination is a red flag that needs prompt medical referral, not "wait and see". [abmp-superior-outcomes-2025]

## Proposed items

16 items. Existing asmt items q033 to q036, q051, c007, c038 to c043 checked first; gait phases, antalgic and Trendelenburg gait and viewing angles are not repeated.

```json
{
  "facts": [
    {"id": "NEW", "text": "Impaired gait is one of the leading causes of falls in older adults, so an abnormal gait is a cue to help the client on and off the table and to stand up slowly.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "medlineplus-walking-abnormalities"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "text": "A new or worsening foot drop or loss of coordination is a red flag for prompt medical referral before massage continues.", "sources": [{"id": "abmp-superior-outcomes-2025"}], "status": "draft", "author": "claude"}
  ],
  "flashcards": [
    {"id": "NEW", "front": "Steppage gait?", "back": "High knee lift to clear a dropped foot; the toes touch down first. Cause: weak ankle dorsiflexors (foot drop).", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Festinating (shuffling) gait?", "back": "Stooped posture, short quick shuffling steps that speed up, little arm swing; classic in Parkinson disease.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Hemiparetic gait?", "back": "Stiff leg swung outward in an arc (circumduction), arm held bent at the side; common after stroke.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Ataxic gait?", "back": "Wide-based, unsteady, staggering walk; can't walk heel to toe. Usually a cerebellar problem.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Waddling gait?", "back": "Side-to-side trunk sway with increased lumbar lordosis, from weak hip and pelvic girdle muscles on both sides.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Scissors gait?", "back": "Knees cross in front of each other with each step, from spastic, tight hip adductors.", "sources": [{"id": "clinical-methods-motor-gait"}, {"id": "medlineplus-walking-abnormalities"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Besides the legs, what to watch when observing gait?", "back": "Posture, arm swing (present and even?), step length and speed, width of base, and how the client turns.", "sources": [{"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Gait finding that needs prompt referral?", "back": "A new or worsening foot drop or loss of coordination.", "sources": [{"id": "abmp-superior-outcomes-2025"}], "status": "draft", "author": "claude"}
  ],
  "questions": [
    {"id": "NEW", "stem": "As a new client walks to the treatment room, the right knee lifts unusually high and the toes slap down first. Which muscle group is most likely weak?", "options": ["Ankle dorsiflexors (tibialis anterior)", "Hip abductors (gluteus medius)", "Ankle plantar flexors (gastrocnemius)", "Hip extensors (gluteus maximus)"], "answer": 0, "explanation": "This is steppage gait. Weak ankle dorsiflexors let the foot drop, so the client lifts the leg higher to keep the toes from dragging.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A client with Parkinson disease on the intake form walks with a stooped posture, short shuffling steps and almost no arm swing. Which session adjustment is most appropriate?", "options": ["Help the client on and off the table and let them stand up slowly", "Work deeply on the calves to lengthen the client's steps", "Advise the client to skip their medication before sessions", "Decline massage because Parkinson disease is a contraindication"], "answer": 0, "explanation": "Shuffling (festinating) gait raises fall risk, so the safe adjustment is help with transfers and time to stand. Medication advice is outside scope, and Parkinson disease is not a contraindication to massage.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "medlineplus-walking-abnormalities"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A regular client who walked normally last month now drags the left foot and stumbles because the left leg won't coordinate. What should the therapist do?", "options": ["Refer the client promptly to a physician before continuing treatment", "Massage the tibialis anterior to strengthen it", "Note the change and reassess at next month's session", "Tell the client it is probably sciatica"], "answer": 0, "explanation": "A new or progressing foot drop or loss of coordination is a red flag for a serious condition. It needs prompt medical referral, not waiting, and the therapist does not name a cause.", "sources": [{"id": "abmp-superior-outcomes-2025"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A client holds the right arm bent against the side, and the stiff right leg swings outward in an arc with each step. This gait is most often seen after:", "options": ["A stroke", "An ankle sprain", "A hamstring strain", "Plantar fasciitis"], "answer": 0, "explanation": "Circumduction of a stiff leg with a flexed, non-swinging arm on the same side is hemiparetic gait, which commonly follows a stroke.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A client walks with feet wide apart, staggers, and cannot walk heel to toe in a straight line. This pattern most suggests a problem with the:", "options": ["Cerebellum", "Ankle dorsiflexors", "Hip abductors on one side", "Plantar fascia"], "answer": 0, "explanation": "A broad-based, unsteady (ataxic) gait with poor tandem walking is typical of cerebellar dysfunction.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A client's trunk sways from side to side with each step, and the lower back is markedly arched. This waddling gait is most associated with weakness of the:", "options": ["Hip and pelvic girdle muscles on both sides", "Ankle dorsiflexors on one side", "Neck flexors", "Muscles of the forearm"], "answer": 0, "explanation": "Waddling gait comes from weak proximal (pelvic girdle) muscles that cannot hold the pelvis level, much like a Trendelenburg gait on both sides.", "sources": [{"id": "statpearls-gait-disturbances"}, {"id": "clinical-methods-motor-gait"}], "status": "draft", "author": "claude"}
  ]
}
```

## Corrections to existing items

None found.

## Cross-check

`perplexity_ask` answered the 19 questions of this batch cold (options shuffled) and matched the key on 18/19; all 6 questions in this note matched. The one disagreement was in the dual-relationships note (wording fixed there).

## Follow-up topics

- Timed Up and Go and Romberg tests (medical screening tools; probably beyond MBLEx scope, include only if the exam outline asks).
