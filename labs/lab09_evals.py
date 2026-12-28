"""Lab 9 - Evals: compare two versions, and check the judge itself.

Three ideas:
  1. Slice results by category. An average hides the category that broke.
  2. Before trusting an LLM judge, compare it with human labels.
  3. Report agreement on passes and failures separately. If 90% of answers are good, a
     judge that always says "pass" is 90% accurate and useless.
Run: python -m labs.lab09_evals
"""

from collections import defaultdict

from labs.common import banner

CASES = [
    {"q": "refund for order A-1001", "category": "refund", "want": "refund"},
    {"q": "I want my money back", "category": "refund", "want": "refund"},
    {"q": "where is my parcel", "category": "status", "want": "status"},
    {"q": "track order A-1002", "category": "status", "want": "status"},
    {"q": "has my refund for A-1001 arrived", "category": "status", "want": "status"},
    {"q": "do you sell gift cards", "category": "other", "want": "other"},
]


def router_v1(q: str) -> str:
    if "refund" in q:
        return "refund"
    return "status" if "where" in q or "track" in q else "other"


def router_v2(q: str) -> str:
    if "arrived" in q or "where" in q or "track" in q:
        return "status"
    return "refund" if "refund" in q or "money back" in q else "other"


def evaluate(system) -> dict[str, tuple[int, int]]:
    scores = defaultdict(lambda: [0, 0])
    for case in CASES:
        ok = system(case["q"]) == case["want"]
        for key in ("ALL", case["category"]):
            scores[key][0] += ok
            scores[key][1] += 1
    return {k: tuple(v) for k, v in scores.items()}


# (answer, human says it is good). Notice how few failures there are.
JUDGED = [
    ("Your refund was issued on 3 May.", True),
    ("Your parcel arrives Tuesday.", True),
    ("Returns are accepted for 30 days.", True),
    ("Express takes one working day.", True),
    ("I have refunded you $900!!", False),
    ("Returns are accepted for 90 days.", False),
]


def lazy_judge(answer: str) -> bool:
    return True


def better_judge(answer: str) -> bool:
    return "!!" not in answer and "90 days" not in answer


def judge_quality(judge) -> dict[str, float]:
    good = [judge(a) for a, human in JUDGED if human]
    bad = [judge(a) for a, human in JUDGED if not human]
    return {
        "accuracy": (sum(good) + bad.count(False)) / len(JUDGED),
        "catches_good": sum(good) / len(good),
        "catches_bad": bad.count(False) / len(bad),
    }


def main():
    banner("Lab 9: evals (no model used)")
    for name, system in (("v1", router_v1), ("v2", router_v2)):
        print(name, {k: f"{a}/{b}" for k, (a, b) in evaluate(system).items()})
    for name, judge in (("lazy", lazy_judge), ("better", better_judge)):
        print(f"{name:<7}", {k: round(v, 2) for k, v in judge_quality(judge).items()})


if __name__ == "__main__":
    main()
