# Scoring

SOS components are each 0–100. Defaults:

| Component | Weight |
|---|---:|
| Historical variant frequency | 0.30 |
| Recent frequency | 0.10 |
| Ease | 0.20 |
| Mark value | 0.15 |
| Pattern reuse | 0.10 |
| Remaining study need (derived from mastery) | 0.15 |

Missing components are omitted and remaining weights are renormalized. Marks are
never inferred unless the source explicitly establishes equal theme values.

Study ROI uses historical coverage, mark value and reuse divided by a
difficulty-adjusted learning cost, then normalizes values to 0–100 for display.
It is a prioritization heuristic, not expected probability.

Course mastery is stored from 0–1. Ranking uses the remaining need (`1-mastery`),
so a newly mastered pattern can move behind the next useful gap after feedback.

Plans target the requested grade plus a configurable safety margin (30% by
default). With uncertain subquestion marks, plans report coverage ranges rather
than false precision.
