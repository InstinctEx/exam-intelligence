# Contributing to Exam Intelligence

Thank you for helping make exam preparation more evidence-based and slightly
less chaotic.

## Ways to contribute

- Report a reproducible bug.
- Improve documentation or synthetic examples.
- Add conservative taxonomy entries and recognition guidance.
- Propose a focused feature with a clear user-facing reason.
- Add tests for edge cases involving variants, missing marks, or uncertainty.

Never contribute copyrighted exam papers, private course documents, answer keys,
student records, or other material you do not have permission to publish.

## Development setup

```bash
git clone https://github.com/InstinctEx/exam-intelligence.git
cd exam-intelligence
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev,documents]'
ruff check .
pytest
```

## Pull requests

1. Open an issue first for substantial changes.
2. Keep each pull request focused on one problem.
3. Add or update tests for behavioral changes.
4. Update documentation and `CHANGELOG.md` when users will notice the change.
5. Confirm that `ruff check .` and `pytest` pass.

Generated statistics must remain deterministic. Semantic or heuristic behavior
must be documented, bounded, and visible to users. Never describe historical
frequency as a prediction probability.

## Commit style

Use short, imperative subjects such as `Add DOCX equation review warning` or
`Fix variant-level frequency calculation`. Clear history beats clever history;
save the jokes for the README and the post-exam group chat.
