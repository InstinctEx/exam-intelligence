# Exam Intelligence Report

> Historical frequency is not a prediction probability. Rankings are transparent study-priority heuristics.

## Dataset

- 4 exam variants
- 3 sittings
- 15 subquestions
- Years: 2024, 2025, 2026

## Highest-frequency topics

| Rank | Topic | Variants | Sittings | Subquestions |
| --- | --- | --- | --- | --- |
| 1 | series | 4/4 (100.0%) | 3/3 (100.0%) | 7/15 |
| 2 | integral | 3/4 (75.0%) | 2/3 (66.7%) | 3/15 |
| 3 | derivative | 1/4 (25.0%) | 1/3 (33.3%) | 1/15 |
| 4 | maclaurin | 1/4 (25.0%) | 1/3 (33.3%) | 1/15 |
| 5 | power_series | 1/4 (25.0%) | 1/3 (33.3%) | 1/15 |
| 6 | sequences | 1/4 (25.0%) | 1/3 (33.3%) | 1/15 |
| 7 | taylor | 1/4 (25.0%) | 1/3 (33.3%) | 1/15 |

## Highest-value patterns

| Rank | Pattern | Historical | Recent (5) | Ease | SOS | ROI |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | series.polynomial_over_exponential.ratio_test | 4/4 (100.0%) | 100.0% | 80 | 91.8 | 100.0 |
| 2 | series.telescoping.partial_fractions | 3/4 (75.0%) | 75.0% | 80 | 77.1 | 96.3 |
| 3 | integral.rewrite_roots_as_powers | 1/4 (25.0%) | 25.0% | 100 | 48.8 | 53.3 |
| 4 | derivative.implicit | 1/4 (25.0%) | 25.0% | 80 | 47.6 | 35.0 |
| 5 | maclaurin.known_expansion | 1/4 (25.0%) | 25.0% | 80 | 47.6 | 35.0 |
| 6 | integral.basic_power | 1/4 (25.0%) | 25.0% | 100 | 45.3 | 45.4 |
| 7 | taylor.derivatives | 1/4 (25.0%) | 25.0% | 55 | 45.3 | 23.0 |
| 8 | sequences.log_rational_same_degree | 1/4 (25.0%) | 25.0% | 80 | 44.1 | 30.4 |
| 9 | integral.improper.infinity | 1/4 (25.0%) | 25.0% | 55 | 41.8 | 20.4 |
| 10 | power_series.interval | 1/4 (25.0%) | 25.0% | 30 | 39.4 | 13.8 |

## Reused question structures

- **series.telescoping.partial_fractions** — m25a-2 ↔ m26a-2 (near_exact, similarity 0.99)
- **series.polynomial_over_exponential.ratio_test** — m24a-1 ↔ m24b-1 (near_exact, similarity 0.99)
- **series.polynomial_over_exponential.ratio_test** — m24a-1 ↔ m26a-1 (near_exact, similarity 0.99)
- **series.polynomial_over_exponential.ratio_test** — m24b-1 ↔ m26a-1 (near_exact, similarity 0.99)
- **series.telescoping.partial_fractions** — m24a-2 ↔ m25a-2 (near_exact, similarity 0.92)
- **series.telescoping.partial_fractions** — m24a-2 ↔ m26a-2 (near_exact, similarity 0.92)
- **series.polynomial_over_exponential.ratio_test** — m24a-1 ↔ m25a-1 (structural, similarity 0.88)
- **series.polynomial_over_exponential.ratio_test** — m24b-1 ↔ m25a-1 (structural, similarity 0.88)
- **series.polynomial_over_exponential.ratio_test** — m25a-1 ↔ m26a-1 (structural, similarity 0.88)

## Minimum pass plan

Target: **5/10**
Safety coverage target: **6.5/10**
Estimated historical coverage: **6.62–6.62/10**

### MUST KNOW

- **series.polynomial_over_exponential.ratio_test** — ~30 min. appeared in 4/4 variants (100.0% historical occurrence); SOS 91.8; study ROI 100.0; ease score 80/100.
- **series.telescoping.partial_fractions** — ~25 min. appeared in 3/4 variants (75.0% historical occurrence); SOS 77.1; study ROI 96.3; ease score 80/100.
- **integral.rewrite_roots_as_powers** — ~20 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 48.8; study ROI 53.3; ease score 100/100.
- **integral.basic_power** — ~20 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 45.3; study ROI 45.4; ease score 100/100.
- **derivative.implicit** — ~35 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 47.6; study ROI 35.0; ease score 80/100.
- **maclaurin.known_expansion** — ~35 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 47.6; study ROI 35.0; ease score 80/100.
- **sequences.log_rational_same_degree** — ~35 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 44.1; study ROI 30.4; ease score 80/100.
- **taylor.derivatives** — ~60 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 45.3; study ROI 23.0; ease score 55/100.
- **integral.improper.infinity** — ~60 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 41.8; study ROI 20.4; ease score 55/100.

### BACKUP POINTS

- None.

### ONLY IF TIME

- None.

### SKIP FOR NOW

- **power_series.interval** — ~100 min. appeared in 1/4 variants (25.0% historical occurrence); SOS 39.4; study ROI 13.8; ease score 30/100.

> Historical coverage is a prioritization heuristic, not a prediction. The actual exam and mark allocation can differ.


## Pattern recipes

### Polynomial divided by exponential series

Canonical pattern: `series.polynomial_over_exponential.ratio_test`

Recognize: `n^k/a^n where a > 1`

Method: ratio_test

Why it works: The exponential factor controls the consecutive-term ratio, whose limit is below one.

1. Define the positive term a_n.
2. Replace every n with n+1 to obtain a_(n+1).
3. Compute |a_(n+1)/a_n| and simplify.
4. Take the limit; L < 1 establishes absolute convergence.

Common trap: Forgetting to invert the denominator term while forming the ratio.

Historical examples:
- math1-2024-a Q1 — `Study convergence of sum n^2/2^n` (synthetic-2024-a.pdf, page 1)
- math1-2025-a Q1 — `Study convergence of sum n^8/e^n` (synthetic-2025-a.pdf, page 1)
- math1-2026-a Q1 — `Study convergence of sum n^3/4^n` (synthetic-2026-a.pdf, page 1)

### Telescoping series by partial fractions

Canonical pattern: `series.telescoping.partial_fractions`

Recognize: `1/[(n+a)(n+a+1)]`

Method: partial_fractions, telescoping

Why it works: Partial fractions turn each term into a difference whose adjacent partial-sum terms cancel.

1. Decompose the term into consecutive reciprocal terms.
2. Write the partial sum and cancel adjacent terms.
3. Take the limit of the remaining boundary terms.

Common trap: Summing before displaying which terms cancel.

Historical examples:
- math1-2024-a Q2 — `Find the sum of sum 1/[n(n+1)]` (synthetic-2024-a.pdf, page 1)
- math1-2025-a Q2 — `Find the sum of sum 1/[(n+1)(n+2)]` (synthetic-2025-a.pdf, page 1)
- math1-2026-a Q2 — `Find the sum of sum 1/[(n+4)(n+5)]` (synthetic-2026-a.pdf, page 1)

### Rewrite roots as powers

Canonical pattern: `integral.rewrite_roots_as_powers`

Historical examples:
- math1-2026-a Q3 — `Evaluate integral sqrt(x) dx` (synthetic-2026-a.pdf, page 2)

### Implicit derivative

Canonical pattern: `derivative.implicit`

Method: implicit_differentiation

Historical examples:
- math1-2024-b Q3 — `Differentiate x^2+y^2=1 implicitly` (synthetic-2024-b.pdf, page 2)

### Maclaurin polynomial from known expansion

Canonical pattern: `maclaurin.known_expansion`

Historical examples:
- math1-2024-a Q3 — `Find the third Maclaurin polynomial of exp(x)` (synthetic-2024-a.pdf, page 2)


## Limitations

- Historical occurrence describes this dataset only; the next exam can differ.
- Difficulty and learning-time estimates are heuristics.
- Missing marks are kept unknown; coverage is shown as a range rather than fake precision.
