# Dual relationships: friends, family, business contacts and partners (depth)

- Area: eth
- Date: 2026-12-11
- Researcher: claude (Perplexity connector, research agent)
- Status: applied
- Kind: depth (area already at target; items add scenarios on managing dual relationships)
- Question asked: perplexity_search (domains abmp.com, amtamassage.org, ncbtmb.org, fsmtb.org): 'massage therapist dual relationships friends family bartering power differential ethics'; pages then opened with perplexity_context.

## Summary

The area already defines a dual relationship, lists examples, and has items on bartering, a friend becoming a client, and social media. This note adds how to manage a dual relationship that a therapist accepts (same policies, same professionalism, no personal talk), why friend-clients may not give honest feedback, how to decline, and NCBTMB's exact standard (avoid dual relationships that could impair judgment or exploit). Sources differ on whether to treat friends and family at all: some therapists refuse, others accept with clear structure. Items therefore test how to handle the relationship, not a blanket ban. The NCBTMB six-month rule on sexual relationships belongs to the sexual-misconduct topic and is not repeated here.

Applied 2026-12-12 by the writer agent: 14 items (eth-f13 to eth-q067).

## Sources

All URLs opened with `perplexity_context` on 2026-12-11. None dropped.

| id | Title | Publisher | URL | Tier | Accessed |
|---|---|---|---|---|---|
| ncbtmb-standards-of-practice | Standards of Practice (existing id): Standard V(b), V(d), VI(a), glossary | NCBTMB | https://ncbtmb.org/standards-of-practice/ | professional | 2026-12-11 |
| abmp-dual-relationships-2018 | Dual Relationships: Avoid Combining Professional and Personal (Laura Allen) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/julyaugust-2018/dual-relationships-avoid-combining-professional-and-personal | professional | 2026-12-11 |
| abmp-dual-relationships-pricing-2019 | Dual Relationships and Pricing (Haines & Reynolds) | ABMP | https://www.abmp.com/massage-and-bodywork-magazine/issues/marchapril-2019/dual-relationships-and-pricing | professional | 2026-12-11 |
| amta-ethics-in-profession-2021 | Ethics in the Massage Therapy Profession | AMTA, Massage Therapy Journal | https://www.amtamassage.org/publications/massage-therapy-journal/ethics-in-massage-profession/ | professional | 2026-12-11 |
| amta-massage-and-ethics-2014 | Massage and Ethics (Christian Bond) | AMTA, Massage Therapy Journal | https://www.amtamassage.org/publications/massage-therapy-journal/massage-and-ethics/ | professional | 2026-12-11 |

## Findings

- NCBTMB defines a dual relationship as any alliance besides the client/therapist one: social, familial, business or other. Standard V(d): avoid dual or multidimensional relationships that could impair professional judgment or result in exploitation of anyone with whom a power differential exists. Standard V(b): don't exploit the influential position for personal or other gain. [ncbtmb-standards-of-practice]
- NCBTMB: treating someone with whom the therapist has a pre-existing ongoing sexual relationship (for example a long-term partner) is discouraged but may be done with informed consent that acknowledges the power differential and the complexities of a dual relationship. [ncbtmb-standards-of-practice]
- Some therapists choose not to treat friends and family at all and refer them to another therapist; that is a legitimate policy and needs no long explanation. [abmp-dual-relationships-pricing-2019, abmp-dual-relationships-2018]
- Therapists who do treat friends and family should set a clear structure: stated prices (including any discount) and the same scheduling and cancellation policies as other clients. [abmp-dual-relationships-pricing-2019]
- Friends and family deserve the same consideration and professional behaviour as any client (start on time, don't reschedule casually); the session is not a social visit, so the therapist keeps their own personal life out of it. [abmp-dual-relationships-2018]
- Business dual relationships (for example a therapist's accountant as a client) can bring resentment or business talk into the session; a professional client doesn't want to give free advice on the table. [abmp-dual-relationships-2018]
- Friends who become clients may not say the pressure is too hard or that they feel uncomfortable, to protect the friendship; one option is to refer them to another therapist. Others say friendship and professionalism can coexist if the therapist sets ground rules. [amta-ethics-in-profession-2021]
- When a client relationship drifts toward friendship, the therapist reinforces the therapeutic role: talk with the client and keep personal matters out of sessions. Within the treatment room the therapist-client relationship applies without exception. [amta-massage-and-ethics-2014]

## Proposed items

14 items. Existing eth items q003, q019, q020, q054, c005, c024, c052, c056 checked first; the basic definition and bartering are not repeated.

```json
{
  "facts": [
    {"id": "NEW", "text": "NCBTMB's Standards of Practice tell therapists to avoid dual relationships that could impair professional judgment or lead to exploitation of anyone with whom a power differential exists.", "sources": [{"id": "ncbtmb-standards-of-practice", "note": "Standard V(d)"}], "status": "draft", "author": "claude"}
  ],
  "flashcards": [
    {"id": "NEW", "front": "NCBTMB definition of a dual relationship?", "back": "Any relationship in addition to client and therapist: social, family, business or other.", "sources": [{"id": "ncbtmb-standards-of-practice", "note": "glossary"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Treating friends or family: what stays the same as for other clients?", "back": "Professional behaviour and policies: start on time, stated fees, same scheduling and cancellation rules.", "sources": [{"id": "abmp-dual-relationships-2018"}, {"id": "abmp-dual-relationships-pricing-2019"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Why might a friend who is a client not give honest feedback?", "back": "They may not say the pressure is too hard or that they feel uncomfortable, to protect the friendship.", "sources": [{"id": "amta-ethics-in-profession-2021"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "Simple way to decline massaging a friend?", "back": "Say you don't work on friends and offer the name of another good therapist. No long explanation needed.", "sources": [{"id": "abmp-dual-relationships-pricing-2019"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "A client relationship is drifting toward friendship. What should the therapist do?", "back": "Reinforce the therapeutic role: talk with the client and keep personal matters out of sessions.", "sources": [{"id": "amta-massage-and-ethics-2014"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "front": "NCBTMB on massaging someone you already have an ongoing sexual relationship with (such as a long-term partner)?", "back": "Discouraged, but allowed with informed consent that acknowledges the power differential and dual-relationship complexities.", "sources": [{"id": "ncbtmb-standards-of-practice", "note": "Standard VI(a)"}], "status": "draft", "author": "claude"}
  ],
  "questions": [
    {"id": "NEW", "stem": "A therapist's sister arrives 20 minutes late for her booked massage and asks for the full hour anyway. The next client is due on time. What should the therapist do?", "options": ["Apply the same late-arrival policy used for every client", "Give her the full hour and make the next client wait", "Charge her double for the inconvenience", "Cancel the session and stop seeing family members"], "answer": 0, "explanation": "Friends and family who are clients get the same professional policies as everyone else. Clear, consistent rules keep the dual relationship manageable and are fair to other clients.", "sources": [{"id": "abmp-dual-relationships-pricing-2019"}, {"id": "abmp-dual-relationships-2018"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "While massaging a close friend, the therapist starts talking about their own divorce. Why is this a problem?", "options": ["The session's focus shifts from the client's needs to the therapist's", "Friends are not allowed to receive massage by law", "It cancels the therapist's liability insurance", "It is not a problem because the friendship came first"], "answer": 0, "explanation": "A session with a friend is still a professional session, not a social visit. The therapist keeps their personal life out of it so the client can focus on the massage.", "sources": [{"id": "abmp-dual-relationships-2018"}, {"id": "amta-ethics-in-profession-2021"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A therapist's own accountant becomes a client. During the massage the therapist wants to ask a tax question. What is best?", "options": ["Keep the session about the massage and ask business questions at a separate time", "Ask briefly, since the client is a professional", "Offer a discount on the massage in exchange for tax advice", "Wait until the client is relaxed near the end, then ask"], "answer": 0, "explanation": "Bringing the business relationship onto the table turns the client's session into work for them. Keep the roles separate.", "sources": [{"id": "abmp-dual-relationships-2018"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "According to the NCBTMB Standards of Practice, which dual relationships should a therapist avoid?", "options": ["Those that could impair professional judgment or lead to exploitation", "Any client who lives in the same town", "Any client referred by a friend", "Any client who buys a gift certificate for someone else"], "answer": 0, "explanation": "Standard V(d) targets dual relationships that could impair judgment or exploit someone, given the power differential. Living nearby or being referred is not itself a dual relationship.", "sources": [{"id": "ncbtmb-standards-of-practice", "note": "Standard V(d)"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A friend who recently became a client winced during deep work but said afterwards that everything was fine. What is the best next step?", "options": ["Check in on pressure during sessions, and offer to refer them to another therapist if speaking up is hard", "Assume they are fine because they said so", "Use more pressure next time to build their tolerance", "End the friendship so the professional relationship is clear"], "answer": 0, "explanation": "Friends may hide discomfort to protect the friendship. The therapist makes feedback easy and offers a referral if the dual relationship gets in the way of honest communication.", "sources": [{"id": "amta-ethics-in-profession-2021"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A therapist wants to give regular sessions to their long-term partner, with whom they had an ongoing sexual relationship well before any massage. Under the NCBTMB Standards of Practice, this is:", "options": ["Discouraged, but allowed with informed consent that acknowledges the power differential and dual relationship", "Always prohibited", "Allowed only after the partner files a report with the state board", "No different from treating any other client"], "answer": 0, "explanation": "NCBTMB discourages massaging someone with whom the therapist has a pre-existing ongoing sexual relationship, but allows it with informed consent that recognises the power differential and the complexities of the dual relationship.", "sources": [{"id": "ncbtmb-standards-of-practice", "note": "Standard VI(a)"}], "status": "draft", "author": "claude"},
    {"id": "NEW", "stem": "A therapist has decided not to treat friends. A neighbour asks for a massage. What is an appropriate response?", "options": ["\"I don't work on friends, but I can recommend a great therapist nearby.\"", "\"I'll do it, but only for free so it stays personal.\"", "\"I'll do it after hours at your house.\"", "\"I'll massage you if you help with my yard work.\""], "answer": 0, "explanation": "Declining and referring is a clear, legitimate way to avoid a dual relationship. The other answers deepen the dual relationship (free work, home visits outside normal policy, or bartering).", "sources": [{"id": "abmp-dual-relationships-pricing-2019"}], "status": "draft", "author": "claude"}
  ]
}
```

## Corrections to existing items

None found.

## Cross-check

`perplexity_ask` answered the 19 questions of this batch cold (options shuffled) and matched the key on 18/19. It disputed the NCBTMB 'spouse' question: Standard VI(a) speaks of a pre-existing ongoing sexual relationship, not of spouses as such. The stem and the matching flashcard were reworded to say exactly that (long-term partner, ongoing sexual relationship that began before any massage). All other items in this note matched.

## Follow-up topics

- State rules on treating family members differ; check the person's state board if they plan to practise on relatives.
