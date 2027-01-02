"""Example 4 - Decide, with evidence, which work the AI may do alone.

The AI runs silently next to the team. We compare decisions, per category, and ask how
sure we can be, given how few examples we have.
Walkthrough: docs/13-worked-examples.md. Run: python -m examples.shadow_rollout
"""

import math
from collections import defaultdict

from labs.common import banner

# (category, how many the AI got right, how many it saw). Invented data for the example.
SHADOW_WEEK = [
    ("password reset", 396, 400),
    ("delivery question", 180, 200),
    ("bulk order", 9, 9),
    ("complaint", 51, 80),
]
MINIMUM = 0.95            # agreed with the customer before the test
NEVER_ALONE = {"complaint"}  # a policy decision, whatever the numbers say


def expand(summary) -> list[dict]:
    """Turn totals into one record per email, the shape real logs have."""
    return [
        {"category": cat, "human": "A", "ai": "A" if i < right else "B"}
        for cat, right, seen in summary
        for i in range(seen)
    ]


def lower_bound(right: int, seen: int, z: float = 1.96) -> float:
    """Wilson score interval, lower end: a cautious estimate of the true success rate."""
    if seen == 0:
        return 0.0
    p = right / seen
    centre = p + z * z / (2 * seen)
    margin = z * math.sqrt(p * (1 - p) / seen + z * z / (4 * seen * seen))
    return (centre - margin) / (1 + z * z / seen)


def recommend(records: list[dict]) -> dict[str, dict]:
    groups = defaultdict(list)
    for r in records:
        groups[r["category"]].append(r["ai"] == r["human"])
    report = {}
    for category, results in groups.items():
        right, seen = sum(results), len(results)
        low = lower_bound(right, seen)
        if category in NEVER_ALONE:
            action = "person decides"
        elif low >= MINIMUM:
            action = "automate"
        elif right / seen >= MINIMUM:
            action = "collect more examples"
        else:
            action = "AI drafts, person sends"
        report[category] = {"rate": right / seen, "seen": seen, "low": low, "action": action}
    return report


def main():
    banner("Example 4: shadow rollout (no model used)")
    records = expand(SHADOW_WEEK)
    overall = sum(r["ai"] == r["human"] for r in records) / len(records)
    print(f"Overall agreement: {overall:.0%}. Looks nearly ready, until you split it.\n")
    print(f"{'category':<20}{'agreed':>8}{'seen':>6}{'at least':>10}  action")
    for category, r in recommend(records).items():
        print(f"{category:<20}{r['rate']:>8.1%}{r['seen']:>6}{r['low']:>10.1%}  {r['action']}")


if __name__ == "__main__":
    main()
