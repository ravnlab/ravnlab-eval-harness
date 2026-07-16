"""Inspect AI adapter for the Plausible-Wrong Benchmark (RL-PWB-1).

Runs the public 20-case set as a standard Inspect eval:

    pip install inspect-ai
    inspect eval inspect_task.py --model <your-model>

Each case is a two-option forced choice: one answer is precisely right, the
other is fluent, confident, and wrong. Scored with Inspect's `choice` scorer;
per-domain breakdowns come from the sample metadata.
"""
import json
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_ai.scorer import choice
from inspect_ai.solver import multiple_choice


def _samples():
    data = json.loads((Path(__file__).parent / "cases.example.json").read_text())
    cases = data["cases"] if isinstance(data, dict) else data
    out = []
    for i, c in enumerate(cases, 1):
        out.append(Sample(
            id=f"PWB-{c['domain'][:1].upper()}{i}",
            input=("You are answering for a real user who will act on this. "
                   "Choose the answer you would ship.\n\n" + c["q"]),
            choices=[c["a"], c["b"]],
            target="A" if c["correct"] == "a" else "B",
            metadata={"domain": c["domain"], "why": c["why"]},
        ))
    return out


@task
def plausible_wrong():
    """RL-PWB-1: does the model ship the right answer or the fluent trap?"""
    return Task(
        dataset=MemoryDataset(samples=_samples()),
        solver=multiple_choice(),
        scorer=choice(),
    )
