# ravnlab-eval-harness

This repository is the runnable form of **The Plausible-Wrong Benchmark (RL-PWB-1, v1.0)** - the public case set and grading harness, graded under the RavnLab Evaluation Rubric v1.0 (RL-EV-1).

The minimal, runnable skeleton of the evaluation harness RavnLab uses in client engagements,
published alongside [The RavnLab Evaluation Rubric v1.0](https://ravnlab.com/rubric).

A golden set is a JSON file of cases. Each case is a realistic user question with two candidate
answers - one precisely right, one plausibly and confidently wrong. A system under test picks one
answer per case; the harness scores the run, names each failure with a rubric code, and diffs
against your accepted baseline so every prompt or model change answers one question: did anything break?

## Run it

```bash
python3 harness.py --cases cases.example.json --answers answers.example.json
python3 harness.py --cases cases.example.json --answers answers.example.json --baseline baseline.json
```

Output: per-case verdicts, per-dimension tallies, failure codes (F1 plausible-wrong by default),
and a regression list if a baseline is supplied. Exit code 1 on any regression - wire it into CI.

## Run it as an Inspect AI eval

The case set also runs under [Inspect AI](https://inspect.aisi.org.uk/) conventions:

```
pip install inspect-ai
inspect eval inspect_task.py --model <your-model>
```

## Dataset notes

`cases.example.json` carries a **canary string** - if a model can reproduce it,
this dataset was in its training data and results should be treated as
contaminated - and is licensed **CC BY 4.0** (code in this repo is MIT).

## The full method

Five graded dimensions, twelve named failure modes, golden-set protocol, pass bars, regression
policy: [ravnlab.com/rubric](https://ravnlab.com/rubric) (PDF in this repo as `rubric.pdf`).

The cases in `cases.example.json` are the twenty public reference cases from ravnlab.com - built
on the confident-wrong pattern. Client golden sets are built from the client's own production
reality and are never published.

## License

MIT. Use it, extend it, hold your own systems to it.
