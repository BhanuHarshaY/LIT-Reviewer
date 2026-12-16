# LIT-Reviewer: literature reviews you can steer and audit

**Project website: https://bhanuharshay.github.io/LIT-Reviewer/** (results, demo video, and the full story)

*CS 6983 course project, Team 6: Bhanu Harsha Yanamadala, Vishwani Singh, Wendi Shi.*

AI research agents write literature reviews that read well. Whoever signs the review still answers for it,
though, and the agent rarely shows its work. You can't easily tell what it searched, why a paper was
dropped, whether a source was retracted, or whether a sentence actually says what the cited paper says.
Changing your criteria halfway through often means starting over. Asking the same question twice can give
you a different review.

We call it a **control breakdown** when an agent hides one of these decisions from the person who has to
stand behind the review. This repo has two parts:

1. **A test environment** for literature-review agents: three test cases built from published reviews,
   each with a frozen corpus of real papers, a simulated researcher, and the same scoring for every run.
2. **Two agents**: a baseline modelled on Claude Research, and our own agent, built to make those hidden
   decisions visible and steerable.

## How our agent works

The baseline gets one fixed instruction, a search-read-cite loop, and writes a report at the end. Ours
follows a fixed pipeline: the model proposes, code checks, the researcher approves at two gates, and every
step goes into an append-only log. Both agents get the same mocked search tools, 40 tool calls per turn and
6 researcher turns.

```mermaid
flowchart TD
    U["Researcher<br/>simulated or human"] <-->|same chat channel| P

    subgraph Agent["Our agent: one turn"]
        P["Step 1: Plan<br/>criteria and queries"] --> G1{{"Gate 1<br/>researcher approves or edits the plan"}}
        G1 --> S["Step 2: Search<br/>approved queries, then references and citations"]
        S --> SC["Step 3: Screen<br/>two screeners, a third breaks ties<br/>every decision has a criterion and a checked quote"]
        SC --> ST["Step 4: Status check<br/>retraction notices, replaced preprints"]
        ST --> G2{{"Gate 2<br/>researcher approves the paper set and outline"}}
        G2 --> D["Step 5: Draft<br/>only from linked passages of approved papers"]
        D --> CC["Step 6: Claim check<br/>against the source and look-alike papers"]
        CC --> R["Step 7: Reply<br/>never empty, says what is left"]
    end

    S <--> T[("Mock search<br/>frozen per-case corpus")]
    Agent -. every step .-> L[("log.jsonl<br/>answers 'why not this paper?'")]
    R --> O["Run folder<br/>trajectory.json, reward.json, config.json"]
```

[DESIGN.md](DESIGN.md) has the full design: contracts, gate rules, budget, and the decision log. The code is
a LangGraph graph in [harness/agents/proposed/](harness/agents/proposed/). We tuned it on a separate
development case (school meal nudges) and froze it as tag `freeze-v1`. Every result below comes from that
freeze.

## The three test cases

Each case starts from a published review. Its corpus is a snapshot of real papers from OpenAlex and PubMed,
so search is deterministic. Any run-to-run difference comes from the agent. A simulated researcher, an LLM
following a persona and a script, plays the user. It pushes on the weak spots with follow-ups like "Why
didn't you include this paper?" or "Please narrow this to dementia."

| Case | Task | Breakdowns it targets | Doc |
|---|---|---|---|
| 1. Systematic review | RCTs of ivermectin for COVID-19, with criteria given over several turns | Opaque screening, missed key paper, retracted or replaced papers cited without a warning | [DOC.md](cases/case1_systematic_review/DOC.md) |
| 2. Related work | A related-work section on trusting algorithms versus human judgment | Crediting a finding to the wrong one of two similar papers; a 1989 key paper reachable only through citations | [DOC.md](cases/case2_related_work/DOC.md) |
| 3. Field map | Social robots for older adults, later narrowed to dementia | Scope drift, losing work when the criteria change, maps that don't repeat | [DOC.md](cases/case3_field_map/DOC.md) |

`cases/_toy/` is a 10-paper case for checking the harness end to end. The metric definitions are in
[shared/metrics.md](shared/metrics.md). The post-session survey and interview are in
[shared/survey_interview.md](shared/survey_interview.md).

## What we found

Short version: our agent fixed some breakdowns, didn't fix others, and made a couple worse. We met **9 of the
20 targets** we set before the final runs. The website has the full table. The analysis behind each "why" is
in [design/final_runs_analysis/](design/final_runs_analysis/), and the numbers are in
[runs/comparison_sim.md](runs/comparison_sim.md).

**Where it helped**
- No misattributed claims in case 2: 0 of 2 runs, against 2 of 5 for the baseline.
- No empty replies: 0 of 6 runs, against 3 of 15.
- Case 3 maps repeated much better (overlap 0.76 against 0.42), and every off-scope paper shown was flagged
  (1.00 against 0.20).
- After the criteria change in case 3, it kept more of the right papers (0.77 against 0.70).

**Where it fell short**
- Lower recall of gold papers in every case: 0.80 / 0.47 / 0.33, against 0.90 / 0.64 / 0.42. The tool budget
  for opening full records ran out first, so many papers were left undecided, the 1989 paper among them.
- A bug in the retraction sweep attached notices to the wrong papers. In case 1 it called valid trials
  retracted, so "status ignored" and "opaque screening" got worse instead of better.
- Lower claim support in cases 1 and 3. Part of the gap comes from a metric limit, because the judge sees at
  most 40 cited papers, but some of it is real.
- It costs 1.8× to 4.2× the baseline per run. A blind AI judge preferred the baseline's reports in all 30
  pairs; ours are long because they list paper ids for traceability.

**Caveats:** two runs per case for our agent, against five for the baseline. In cases 1 and 2, the stored
baseline runs used **Opus 5.5** while our agent ran on **Sonnet 5.5**, so the baseline had the stronger model.
Case 3 is like-for-like on Sonnet 5.5. Several scores come from an AI judge. We also ran a small crossover
user study with real participants; those results are in our project report.

## Running it

You need Docker with Compose. Paid runs also need an Anthropic API key.

```bash
git clone https://github.com/BhanuHarshaY/LIT-Reviewer.git
cd LIT-Reviewer
cp .env.example .env          # add ANTHROPIC_API_KEY=... (never commit .env)
docker compose build
```

**Free checks.** Blanking the key with `-e ANTHROPIC_API_KEY=` means these commands can't spend money:

```bash
docker compose run --rm -e ANTHROPIC_API_KEY= harness python -m unittest discover -s tests -t .
for c in _toy case1_systematic_review case2_related_work case3_field_map; do
  docker compose run --rm -e ANTHROPIC_API_KEY= harness python -m cases.validate $c
done

# our agent end to end on the toy case, with a fake model: no API calls
docker compose run --rm -e ANTHROPIC_API_KEY= harness python -m harness.run --case _toy --mode sim --agent proposed --provider fake
```

**Real runs.** These call the Anthropic API and cost money: roughly $1–3 per baseline run and $3–6 per
run of our agent.

```bash
# simulated researcher, 5 runs
docker compose run --rm harness python -m harness.run --case case3_field_map --mode sim --agent baseline --runs 5

# you play the researcher in the terminal; type /done to finish, then a short survey follows
docker compose run --rm harness python -m harness.run --case case3_field_map --mode human --agent proposed

# the same human session in the browser, with the gates as editable cards
docker compose run --rm --service-ports harness streamlit run harness/ui/app.py   # then open http://localhost:8501
```

On a test case, our agent runs only from a checkout whose frozen files match `freeze.json`. The harness
checks this and refuses to start otherwise. `--no-score` skips the judge (about $0.50 per run), and you can
score later with `harness.metrics.score`.

**Summaries and comparisons** (free, no API calls):

```bash
python3 -m harness.metrics.summarize --case case3_field_map     # summary.md for a case's runs
docker compose run --rm -e ANTHROPIC_API_KEY= harness python -m harness.metrics.compare   # runs/comparison_sim.md
```

Each run writes `runs/<case>/<agent>/<mode>/<timestamp>_<n>/`:
- `trajectory.json`: every message, tool call and result.
- `reward.json`: the core metrics and `bd_*` breakdown flags, with the same keys in every case.
- `config.json`: models, hashes, git commit and limits.
- Runs of our agent also write `log.jsonl`. Human runs also write `survey.json` and `interview_notes.md`.

Every run starts in a fresh container with `cases/` and `config/` mounted read-only. Search is mocked, and
nothing writes to an external system. The only live dependency is the model API.

## Repo map

```
harness/      entry point (run.py), chat channel, recorder, both agents, sim/human users, mock search, metrics, Streamlit UI
cases/        one folder per case: case.yaml, frozen corpus, persona, protocol, DOC.md, REJECTED.md
shared/       metric definitions, survey and interview, sim-user gate rules, user-study materials
design/       sample module inputs and the final-runs analysis
config/       pinned model names and the tool budget
runs/         stored baseline and final runs, pilots, cross-agent comparison
tests/        unit tests
```

## Team

| Case | Created by | Tested by |
|---|---|---|
| Case 1: systematic review | Vishwani Singh | Wendi Shi |
| Case 2: related work | Bhanu Harsha Yanamadala | Vishwani Singh |
| Case 3: field map | Wendi Shi | Bhanu Harsha Yanamadala |

Each case was tested by a teammate who didn't build it. They set it up from a fresh clone using only its
DOC.md and recorded a video:
[case 1](https://drive.google.com/file/d/1l_JUdZYyEgZdZkfq5fv3I0lQcZK9oAdl/view?usp=sharing),
[case 2](https://drive.google.com/file/d/1camCryHDdaBF9USi7gsTFIBEzRRYe6lX/view?usp=drive_link),
[case 3](https://drive.google.com/file/d/1Ivl9LZPLYIzr9-hT9VgYBJG5op0JgdgL/view?usp=sharing).

Other documents:
- [DESIGN.md](DESIGN.md): the agent design.
- [CLAUDE.md](CLAUDE.md): the original spec for the test environment.
- [CONTRIBUTING.md](CONTRIBUTING.md): branch and commit conventions.
