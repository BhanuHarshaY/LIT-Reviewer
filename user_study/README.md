# User study (CS 6983, Team 6)

Within-subjects crossover study with two participants (P1, P2) and four sessions.
P1 used Baseline on Case A (case1_systematic_review), then Proposed on Case B (case3_field_map).
P2 used Proposed on Case A, then Baseline on Case B. Records use participant codes only.

## Contents

- `User Study Draft (English).md`: the report draft, with the protocol, consent form, survey and interview questions in its appendix.
- `data/<case>/<agent>/human/<user>_session<n>/`
  - `survey.json`: post-session questionnaire (raw NASA-TLX, five subscales, 0-100; eight 7-point Likert items).
  - `addendum.json` (second session only): which system the participant preferred, and why.
  - `interview_notes.md`: the interviewer's notes from the post-session interview.

Session outputs (chat transcripts, agent logs, run configs and automated scores) are not included.
