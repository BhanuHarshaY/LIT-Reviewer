# Moderator checklist (user study, DESIGN.md §8)

**DRAFT.** One page per participant, about 85 minutes. Both systems run on Sonnet 5.5 (OD23), with the
`anthropic` provider and no scoring during the session (the UI never scores).

## Schedule

| Participant | Session 1 | Session 2 |
|---|---|---|
| P1 | Baseline · case 1 | Proposed · case 2 |
| P2 | Proposed · case 3 | Baseline · case 2 |
| P3 | Baseline · case 3 | Proposed · case 1 |
| P4 | Proposed · case 2 | Baseline · case 1 |
| P5 | Baseline · case 2 | Proposed · case 3 |
| P6 | Proposed · case 1 | Baseline · case 3 |

Case ids: case 1 = `case1_systematic_review`, case 2 = `case2_related_work`, case 3 = `case3_field_map`.

## Before the participant arrives

- [ ] The study laptop has its own clone made for the study (on Windows:
      `git clone -c core.autocrlf=false https://github.com/BhanuHarshaY/LIT-Reviewer`), so line endings match
      the freeze hashes. In it, set the name and email your commits should carry (`git config user.name "..."`
      and `git config user.email "..."`), and sign in to GitHub once:
      `git push --dry-run origin HEAD:refs/heads/push-check` asks for the sign-in and pushes nothing.
- [ ] The checkout is the freeze: `git checkout freeze-v1`, then `python -m harness.freeze --check` passes.
      A proposed session on a test case is refused otherwise (DESIGN.md §6), and the setup page shows why
      before Start. The tree must be clean: no edited or untracked files outside `runs/`.
- [ ] After any checkout, **stop the app and start it again**. Reloading the page keeps the code already
      loaded, so it could run old code that is recorded as frozen.
- [ ] `.env` holds `ANTHROPIC_API_KEY` (never commit it). The app reads it from there, and the setup page
      says so if it can't. Laptop charged, notifications off.
- [ ] Print the `protocol.md` briefing for **both** of today's cases, with its card: case 1 has a criteria
      card, case 2 a context card, case 3 no card.
- [ ] The list that matches names to participant codes is on paper or on your own computer, never in the repo.
- [ ] Open the consent form. Have this checklist and a timer ready.

## Start each session (from the repo folder)

Session 1 (example: P1, baseline, case 1):

```powershell
python -X utf8 -m streamlit run harness/ui/app.py --server.address 127.0.0.1 -- --case case1_systematic_review --agent baseline --provider anthropic --study-session 1
```

Session 2 (example: P1, proposed, case 2):

```powershell
python -X utf8 -m streamlit run harness/ui/app.py --server.address 127.0.0.1 -- --case case2_related_work --agent proposed --provider anthropic --study-session 2
```

Keep both options in every command. `-X utf8` makes Python read the repo's files as UTF-8: Windows doesn't by
default, and then no case loads. `--server.address 127.0.0.1` keeps the app reachable from this laptop only,
not from others on the same Wi-Fi. Open http://localhost:8501.

Start the app fresh for **every** session with that session's command, and don't use "New session": it
keeps the last session's case and agent. Before pressing Start, **check all four fields** on the setup page
against the schedule: Case, Agent, Provider (`anthropic`) and User study.

## During the participant's visit

| Time | Step |
|---|---|
| 0–5 | Consent form signed. Assign the next participant code. Say we test the tools, not them. |
| 5–10 | Session 1: read the case briefing (protocol.md, "Human mode"), hand over the case's card (case 1 criteria, case 2 context, case 3 none), give the 2-minute introduction (tutorials.md) for this system. |
| 10–30 | Session 1 task, about 20 minutes. Say when 5 minutes are left. Don't help with the task. |
| 30–35 | Survey on screen. The participant types their code (e.g. `P1`). Every question needs an answer or an explicit Skip. |
| 35–43 | Interview: the 5 questions in the run's `interview_notes.md`. Type notes there as they speak. Write "their advisor" or "their lab", never names of people, labs or places. |
| 43–45 | Break. Stop the app and start it with the session 2 command. Check all four fields. |
| 45–75 | Session 2: same steps, with the other system and case. After the survey, the comparison question appears (Study session 2 only). |
| 75–85 | Interview for session 2. Thank them. Remind them they can withdraw until 9 pm today (consent form). |

## If something goes wrong

- **The session stops early** (error, timeout, "End session now"): the run folder gets `study.json` but no
  survey. Write the participant code, the run folder and what happened in your notes, and tell the team.
  Without a survey, that session can't be paired by code automatically.
- **The app freezes:** wait one minute (a reply can take that long), then reload the page. Don't start
  another session for the same participant and system without asking the team.
- **The participant wants to stop or withdraw:** stop. Ask whether to keep or delete their records. Until
  9 pm that day, deleting the run folders is enough.

## Same day, after the participant

- [ ] Check each run folder: `trajectory.json`, `config.json`, `study.json`, `survey.json`,
      `interview_notes.md` (and `addendum.json` after session 2). Session 2's `addendum.json` should have
      `session_1_problems: []`.
- [ ] **Check the free text before committing: the repo is public.** For each run folder:

      ```powershell
      python -m harness.survey.review_text runs/<case>/<agent>/human/<timestamp>_<n>
      ```

      It lists everything the participant typed (chat, gate notes and edits, the comparison reason) and your
      interview notes, and marks emails, phone numbers and web addresses with CHECK. Under each chat message
      and gate answer, "also in" lists every other place in the folder with the same words: `log.jsonl` keeps
      a copy of every message, and the agent repeats what it was told in its searches, later cards and
      replies. Read every line, not only the marked ones. Reword names of people, labs, universities and the
      titles of their own work in every place listed, editing the files in place in a text editor. Then check
      that each name is gone, including where the agent used it in its own wording:

      ```powershell
      python -m harness.survey.review_text runs/<case>/<agent>/human/<timestamp>_<n> --find "Dr Smith"
      ```

      If you edited `log.jsonl`, repair its hash chain (each line holds a hash of the line before):

      ```powershell
      python -m harness.survey.review_text runs/<case>/<agent>/human/<timestamp>_<n> --rechain
      ```

      Then run the first command again: it must show no FIX lines. Don't leave copies or backups of files
      under `runs/` (except `runs/_pilots/`): `git add runs/` would publish them, and a file name with a space
      in it makes the freeze check refuse every proposed session.
- [ ] **After 9 pm** (the withdrawal deadline in the consent form), check [contact: TBD] for withdrawals and
      delete the run folders of anyone who withdrew.
- [ ] Then commit the day's run folders on a branch for the day (HEAD is not on a branch after
      `git checkout freeze-v1`, so a commit there can't be pushed and is lost the next day). Replace `<N>`
      with the study day (1, 2, …), and run the lines **one at a time**, reading each one's output first:

      ```powershell
      git switch -c study-day-<N>
      git add runs/
      git status
      git commit -m "data(study): user-study runs, day <N>"
      git push -u origin study-day-<N>
      git log -1 --stat
      ```

      `git status` should list only files in today's run folders. If `git switch -c` says the branch already
      exists, that day's number is taken: stop and check. Go back to the freeze only when `git push` ended
      without an error and `git log -1 --stat` shows today's folders, because the checkout takes them off the
      disk:

      ```powershell
      git checkout freeze-v1
      ```

      Open a PR for the branch. Untracked run folders don't block the freeze check; a commit does, which is
      why it waits for the day's last session. Both sessions of a participant are on the same day, so session 2
      still finds session 1's folder. Next day, start from `git checkout freeze-v1` and restart the app.
- [ ] File the consent form apart from the data.

## Interface pilot (before the study, not analysed)

One person outside the team runs one session with each system on the dev case, to test the interface only.
The dev case needs no freeze. Use `--study-session none`. `.env` needs `ANTHROPIC_API_KEY` and, for the
proposed pilot on Gemini, `GEMINI_API_KEY`.

The pilot is not study data. After each pilot session, move its run folder from
`runs/dev1_school_meal_nudges/<agent>/human/` to `runs/_pilots/` (gitignored), so it isn't mixed with the
dev runs or committed.

In the baseline pilot session, take a screenshot after the assistant's first reply, before the pilot types
anything, and save it in `runs/_pilots/`. It is the picture for the baseline tour (tutorials.md).

```powershell
python -X utf8 -m streamlit run harness/ui/app.py --server.address 127.0.0.1 -- --case dev1_school_meal_nudges --agent proposed --provider gemini --study-session none
```

```powershell
python -X utf8 -m streamlit run harness/ui/app.py --server.address 127.0.0.1 -- --case dev1_school_meal_nudges --agent baseline --provider anthropic --study-session none
```

The baseline runs only on Anthropic, so its pilot session also checks the baseline in the UI with a real
model.
