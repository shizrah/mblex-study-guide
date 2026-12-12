### Added
- Option rationales for the 20 newest questions (asmt-q065 to q076, eth-q055 to q060, ap-q036 and q037), so every question now explains its wrong options.
- The timed test has an End test button (with a confirm step) that scores what you've answered. A full exam ended early isn't added to the mock exam history.
- Star and Flag buttons in smart practice and in the mock exam answer review, matching the area quiz.
- `validate.py` warns when a question has no option rationales or is missing one for a wrong option.

### Fixed
- Finishing a misses review showed "Try again" and "Review misses" side by side, and both did the same thing. It now offers "Review remaining misses" and, in an area, "Take the full quiz".
- The results text said only full exams feed the readiness estimate. Every answered question does, so the wording now says that.
- Progress said "no quiz yet" after a mock exam. It now says "no area quiz yet" / "best area quiz", since that row only tracks area quizzes.
- On a phone, the intro text pushed each mock exam question's Next button under the bottom bar. The intro now hides while a test runs, and the page keeps the question in view.
- Today's "Review misses" button did nothing while a timed test was running. It now opens the running test.
- README content counts updated (342 questions, 34 diagrams).
