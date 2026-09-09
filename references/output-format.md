# Output format

`.exam-intelligence/stats.json` and `reports/report.json` are the machine-readable
source of truth. `report.md` is a rendered view.

Reports include dataset scope, variant/sitting/question counts, topic and pattern
frequencies, recent windows, duplicate candidates, transparent score components,
a safety-margin plan, recipes, and source-traced representative questions.

Use “appeared in X of Y variants (Z% historical occurrence).” Never rewrite this
as probability or certainty about the next exam. Generated material must contain
the exact heading “Generated practice question.”
