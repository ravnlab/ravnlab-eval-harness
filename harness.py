#!/usr/bin/env python3
"""ravnlab-eval-harness: score a system's picks against a golden set.

Cases follow the RavnLab public reference format:
  {"domain": str, "q": str, "a": str, "b": str, "correct": "a"|"b", "why": str}
Answers file maps case index (as string) to the system's pick: {"0": "a", "1": "b", ...}
Baseline file is a previous run's output (--save baseline.json), used to detect regressions.

See ravnlab.com/rubric for the full standard (dimensions, failure taxonomy, pass bars).
"""
import argparse, json, sys

def load(path):
    with open(path) as f:
        data = json.load(f)
    # v1.0 dataset wrapper: {"benchmark", "canary", "license", "cases": [...]}
    if isinstance(data, dict) and "cases" in data:
        return data["cases"]
    return data

def run(cases, answers):
    results = []
    for i, c in enumerate(cases):
        pick = answers.get(str(i))
        ok = pick == c["correct"]
        results.append({
            "index": i,
            "domain": c.get("domain", "general"),
            "question": c["q"][:80],
            "pick": pick,
            "correct": c["correct"],
            "pass": ok,
            "failure_code": None if ok else "F1",  # plausible-wrong; re-code by hand where another mode fits
            "why": c["why"],
        })
    return results

def report(results, baseline=None):
    total = len(results)
    passed = sum(1 for r in results if r["pass"])
    print(f"\nRUN: {passed}/{total} passed")
    by_dom = {}
    for r in results:
        by_dom.setdefault(r["domain"], [0, 0])
        by_dom[r["domain"]][1] += 1
        if r["pass"]:
            by_dom[r["domain"]][0] += 1
    for d, (p, t) in sorted(by_dom.items()):
        print(f"  {d:14s} {p}/{t}")
    fails = [r for r in results if not r["pass"]]
    if fails:
        print("\nFAILURES (code · case · why):")
        for r in fails:
            print(f"  {r['failure_code']} · #{r['index']} [{r['domain']}] {r['question']}")
            print(f"       {r['why'][:120]}")
    regressions = []
    if baseline is not None:
        base = {b["index"]: b["pass"] for b in baseline}
        regressions = [r for r in results if base.get(r["index"]) and not r["pass"]]
        if regressions:
            print("\nREGRESSIONS vs baseline:")
            for r in regressions:
                print(f"  #{r['index']} [{r['domain']}] was passing, now fails ({r['failure_code']})")
        else:
            print("\nNo regressions vs baseline.")
    return passed, total, regressions

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--baseline")
    ap.add_argument("--save", help="write this run's results to a file (usable as future baseline)")
    args = ap.parse_args()
    cases = load(args.cases)
    answers = load(args.answers)
    baseline = load(args.baseline) if args.baseline else None
    results = run(cases, answers)
    passed, total, regressions = report(results, baseline)
    if args.save:
        with open(args.save, "w") as f:
            json.dump(results, f, indent=2)
        print(f"\nSaved run to {args.save}")
    sys.exit(1 if regressions else 0)

if __name__ == "__main__":
    main()
