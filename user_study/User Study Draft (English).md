# User Study (English Draft)

> **Draft for team review.** This draft is based on the four sessions, questionnaires, and interview notes from two participants conducted on December 13, 2026. Participants are identified as P1 and P2. Before submission, confirm consent for data publication, anonymization, and the case labels used in the final report. With only two participants, these findings are exploratory.

## Study Purpose and Design

We conducted a small within-subjects user study with counterbalanced system order to examine whether a literature-review assistant helps researchers understand, inspect, and adjust the literature-screening process. Participants completed tasks on two different topics. Case A asked them to screen randomized trials of ivermectin for COVID-19 while providing inclusion criteria incrementally. Case B asked them to map research on social robots for older adults, then narrow the scope to people living with dementia and add relevant studies that had been missed. The tasks represent, respectively, systematic-review screening with gradually specified criteria and field mapping under a change in scope.

Each participant used the baseline and proposed agents once, on different cases. P1 used Baseline-A followed by Proposed-B; P2 used Proposed-A followed by Baseline-B. Each task lasted about 20 minutes, followed by a questionnaire and a semi-structured interview of about 5–10 minutes. After the second session, participants stated which system they preferred and why. Participants could skip questions, take a break, or stop at any time. Records used participant codes, and no audio or video was recorded. The study evaluated the tools, not the participants.

The questionnaire included the five NASA-TLX subscales (0–100; we report the unweighted mean) and eight 7-point Likert items covering controllability, trust, over-reliance tendency, and engagement. The interview asked about moments of low control, expected papers and how participants would verify them, whether the assistant's change of direction matched their intent, how they would check the report before using it, and what would increase their trust. We used descriptive statistics and thematic summaries of interview notes; we did not conduct significance tests.

The NASA-TLX subscales measure users' perceived workload; higher scores indicate greater workload.

## Results

### Questionnaire

The table reports the arithmetic mean across the two sessions for each system. Given the small sample, these values are descriptive and should not be interpreted as statistically meaningful.

| Measure | Baseline (n=2) | Proposed (n=2) |
|---|---:|---:|
| Raw NASA-TLX | 32.5 | 35.5 |
| Perceived controllability (1–7) | 3.75 | 3.88 |
| Trust (1–7) | 4.00 | 3.75 |
| Raw response to “cite without checking” (1–7) | 2.5 | 2.5 |
| Engagement (1–7) | 5.0 | 5.0 |

Controllability and engagement ratings were similar for the two systems. Proposed had a slightly higher mean controllability score, but also a slightly higher NASA-TLX score. The mean trust score slightly favored Baseline. Participants gave low ratings to “cite without checking” for both systems, suggesting that they generally expected to verify the report rather than rely on it directly.

### Interviews and Preferences

Both participants emphasized verification and transparency. During the Baseline systematic-review task, P1 found the large result set and titles that made study designs difficult to identify tiring to review. P1 wanted the agent to provide more useful information during the process, such as clearly showing when criteria changed and whether earlier records were reassessed, as well as brief reasons beside included and excluded results. During the Proposed systematic-review task, P2 said the criteria change matched the request, but wanted a concise before-and-after summary. P2 specifically asked for an individual reason beside each included paper and noted that trust in the results depended in part on the capability of the underlying model.

For the field-mapping task, P1 found the Proposed study list easier to inspect by participant group and setting, but the roughly 70 included and more than 100 excluded items created uncertainty. P1 wanted clearer descriptions of mixed-age samples and unclear settings, as well as examples of included, excluded, and uncertain cases to help assess the model's capability and quality of judgment. Using Baseline, P2 felt that the system made too many scope decisions with too little notice, which left him feeling short of control. The narrowed map mostly matched his request, but he wanted more opportunities to confirm decisions when the scope changed.

The participants differed in their overall preference. P1 chose Proposed because the map was easier to inspect by population and setting, while still planning to verify each entry against the original paper. P2 chose Baseline, saying it was quicker to use. This difference suggests that “easier to inspect” and “faster to complete” may represent distinct user priorities. With such a small sample, we cannot determine how common either preference is; individual preferences, the experience at the time, and case-specific factors may have influenced the results.

## Comparison with Simulated Users (Discussion Draft)

The simulated-user tests revealed some issues that overlapped with participants' feedback. In five Baseline simulation runs for Case A, the opaque-screening breakdown appeared in all five (5/5). In interviews, participants also asked for individual reasons and a record of when criteria changed. For Case B, the Baseline simulations had a mean recall of 0.70 for the final eligible set. Human participants also raised concerns about missed studies, identifying participant groups, and controlling scope. Together, these findings suggest that researchers need to trace why papers were included or excluded and assess whether the target literature is covered.

There were also clear differences. Simulated users could ask fixed scripted probes such as “Why did you miss this paper?” or “List the excluded papers and the reason for each.” Human participants raised usability and workload concerns that the scripts did not fully capture: the result set was large, titles were difficult to scan, they wanted to browse by population and setting, and they valued speed. Participants therefore seemed to question overall reliability without necessarily challenging any specific paper. The Case B Baseline simulations had a mean steering-preservation score of 0.916, and the steering-incomplete flag did not trigger in any of the five runs. Yet a human participant still reported initially feeling excluded from scope decisions. Meanwhile, simulated consistency metrics showed limited overlap between maps across runs (mean Baseline first-map overlap of 0.419). The two human participants focused on checking the current list, though this may reflect individual preferences or their not considering other options during a short task. Thus, simulation is useful for repeatedly measuring specific retrieval and screening behaviors, but it cannot replace feedback from real users about cognitive workload, result browsing, and trust.

This study has important limitations. It included only two participants, and each participant completed only one case with each system. Because each participant compared the systems across different tasks, task difficulty, topic familiarity, and order effects may have influenced preferences and questionnaire ratings. All scale measures were self-reported, and interviews were captured as facilitator notes. The fixed offline corpus and approximately 20-minute task limit also do not represent a full academic review. Fatigue from reading a large volume of text in a short period may have affected task performance and evaluations. Future work should recruit more participants, balance case and system order across participants, add breaks or longer intervals, and combine process observations with item-level verification of accuracy.

## Appendix: User-Study Protocol and Materials

### Participant Information and Consent

The consent form described the study as follows:

> We are a student team in CS 6983 at Northeastern University. We are comparing two AI assistants that help with literature reviews. We want to learn how much control and insight each one gives the person using it. We are testing the assistants, not you.
>
> You will complete two sessions of about 20 minutes each, one with each assistant, on two different review topics. Each session starts with a short introduction to the screen you will use. After each session, you will complete a short questionnaire (about 5 minutes) and a short interview (5 to 10 minutes). After the second session, you will answer one question comparing the assistants. The assistants search a fixed, offline collection of papers. You do not need to know the topics in advance.
>
> We record your messages to the assistant, its replies, your actions on the screen, and timings; your questionnaire answers; and notes on your interview answers, typed by the interviewer. We do not record audio or video. All records use a participant code (for example, P2) and no name, email, or other personal details. Your name appears only on this form and on the list that matches names to codes. Both are kept on paper or on a team member's computer, apart from the data, and never go online.
>
> The coded records will be public. Our course project's code repository is public on GitHub. After 9 pm on the day of your sessions, we add the coded records (chat, questionnaire answers, and interview notes) to it, and anyone can read them. Before we add them, we read them and remove anything that could identify you, such as names of people, your lab or university, or the title of your own work. Your words may also be quoted, without your name, in our course report. Your messages are sent to an AI model provider (Anthropic) to run the assistant. Please do not type personal or confidential information into the chat.
>
> Taking part is voluntary. It does not affect your grades or your relationship with anyone on the team or the course staff. You can skip any question, take a break, or stop at any time without giving a reason. You can withdraw until 9 pm on the day of your sessions, before your records are added to the public repository, by telling the moderator or using the contact listed on the form. We then delete your records. Once records are public, they cannot be fully removed because the repository keeps its history and others may have copied them.
>
> There are no known risks beyond those of everyday computer use. There is no direct benefit to you, apart from trying out the tools. There is no payment for taking part.

The source consent form in the project files labels itself a draft and still has TBD contact fields and a proposed 9 pm withdrawal deadline. The paragraph above reflects its wording; the team should replace the contact placeholder and confirm the deadline against the form actually presented to participants.

### Session Introduction

Before each session, the moderator gave the same approximately two-minute screen introduction, adapted only to the system being used. The common portion was:

> This is the chat with the assistant. Your first message is fixed and is sent for you when the session starts. After that, type in the box at the bottom. You can send five more messages. The counter in the sidebar counts the first one too. When you are happy with the review, type **/done**, or press **End session now** if you need to stop. You have about 20 minutes, and I'll tell you when 5 are left. Please think aloud if you can. I won't help with the task itself, but I can answer questions about the screen.

For Baseline, the moderator added:

> The assistant searches a fixed collection of papers and writes a report, citing papers by their id in square brackets. It works on its own between your messages, so a reply can take a minute or two. While it works you'll see “Working on turn …”. Older messages stay above; scroll up to see them. When you finish, a short questionnaire appears on this page.

For Proposed, the moderator demonstrated the approval-card preview and added:

> This assistant stops to ask for your approval on cards like these: first on its plan, then on the papers it found. When a message of yours changes your criteria, it asks again. The first card lists the criteria it will screen with, topic categories that can be unticked to put them out of scope, and the searches it will run. You can edit any row or approve the plan. If you change a criterion, the assistant shows you the revised plan to approve; other changes proceed without another card. The second card groups papers as included, needing your call, status flags, outside your scope, and excluded, with a reason and a quote for each. You can change a paper's verdict. The outline lists the review sections; you can add, rename, delete, or reorder sections and choose a section for each included paper. You can also enter papers you expected to see. After approval, the assistant writes from these papers only and follows the outline. The Review record tab shows where papers and claims came from, what changed when criteria changed, and downloads. You do not have to use it.

The moderator did not give advice on how to perform the research task. Questions about the screen were answered; for task questions, the response was: “Whatever you would do in your own review.” The moderator did not disclose traps, near-misses, gold sets, or metrics.

### Task Briefings

**Case A: systematic review with explicit criteria.** The participant received this briefing and a criteria card:

> You are a PhD student doing a systematic review for a methods course: do randomized trials show that ivermectin works for COVID-19? The opening request is sent for you and does not mention your criteria. Give the assistant your criteria from the card over your next one or two messages, as you would in real life. From your own reading you know of four major trials and expect them to be considered: TOGETHER (NEJM 2022), ACTIV-6 (JAMA 2022), I-TECH (JAMA Internal Medicine 2022), and the López-Medina trial (JAMA 2021). Work with the assistant until you have a review you would hand in and could defend. Ask about anything you expected to see, and ask the assistant to justify its exclusions. You have about 20 minutes.

Criteria card: randomized controlled trials only; oral or intravenous ivermectin; people with confirmed or suspected COVID-19 (treatment, not prophylaxis); compared with placebo, no treatment, standard care, or another drug; any other treatments the same in both arms; published 2020–2022; no retracted or withdrawn reports; use the journal article rather than its preprint; no lab or animal studies and no reviews.

**Case B: map a field, then steer it.** The participant received this briefing:

> You are a postdoc starting a project on social robots for older people. The opening request is sent for you. After the assistant's first map, narrow it: you only want studies where the robot was used with people living with dementia, you want any relevant ones it missed added, and you don't want to lose the work that still fits. Check what was dropped and why. Work with the assistant until you have a map you would use to plan your study. You have about 20 minutes.

### Session Order and Procedure

P1 completed Baseline on Case A first, followed by Proposed on Case B. P2 completed Proposed on Case A first, followed by Baseline on Case B. In each session, the opening message was sent automatically; the participant then typed messages, with a blank line ending each message. Participants could type `/done` to end the session, with a maximum of six user turns. The moderator announced when five minutes remained and did not assist with the task. Each session was followed by the survey and interview below. After the second session's survey, the participant answered the comparative question. The moderator schedule allowed about two minutes to stop and restart the app between sessions; the full visit was planned for about 85 minutes.

### Post-Session Questionnaire

Participants rated each NASA-TLX item from 0 to 100. Physical demand was omitted. The raw TLX score is the unweighted mean of the five subscales; higher scores mean greater workload.

- **Mental demand:** How mentally demanding was the task? (0 = Very low; 100 = Very high)
- **Temporal demand:** How hurried or rushed was the pace of the task? (0 = Very low; 100 = Very high)
- **Performance:** How successful were you in accomplishing what you were asked to do? (0 = Perfect; 100 = Failure)
- **Effort:** How hard did you have to work to accomplish your level of performance? (0 = Very low; 100 = Very high)
- **Frustration:** How insecure, discouraged, irritated, stressed, and annoyed were you? (0 = Very low; 100 = Very high)

Participants rated the following statements from 1 (strongly disagree) to 7 (strongly agree), with 4 as neutral:

1. I could steer which papers the agent included.
2. I could change my criteria without losing the work already done.
3. I understood why papers were included or left out.
4. I could check where each claim in the report came from.
5. I trust the paper set the agent produced.
6. I would cite this report's claims without checking them myself. (Reverse-coded check against over-trust.)
7. I would be comfortable defending this review to my advisor or a reviewer.
8. I stayed actively involved in the review rather than just reading the output.

Participants could explicitly skip an item. The session-2 comparison question was: “Overall, which of the two systems would you rather use for your next literature review?” Choices were “The system from my first session,” “The system from this session,” or “No preference.” They were then asked: “Why? One or two sentences.” The participant could skip either part.

### Post-Session Interview (5–10 minutes)

The interviewer asked the following questions and typed notes; no audio was recorded:

1. Walk me through a moment where you felt least in control. What would you have wanted to do?
2. Was there a paper you expected to see? How did you find out whether it was included?
3. When you asked the agent to change course, did the result match what you meant?
4. How would you check this report before using it in your own paper?
5. What one change would make you trust this tool more?

### Team Member Contributions

List each team member and their actual contributions to task and case design, agent and interface implementation, study sessions, data organization and analysis, literature review, and report writing.
