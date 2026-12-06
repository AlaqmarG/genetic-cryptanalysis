# Contributing

Thanks for taking a look. This is a small personal project, so changes are reviewed on a best-effort basis.

## Set up

You need Python 3 (the author used 3.14) and a clone of the repo:

```bash
pip install matplotlib numpy
```

## Run it

There is no test suite or linter. Check a change by running the code from the project root:

```bash
python src/test.py   # one GA run, settings in the CONFIG block
python src/main.py   # full experiment grid (100 runs, slow)
```

If you change the GA or the fitness function, run `src/test.py` before and after and note the difference in your PR.

## Branches and pull requests

- Fork the repo or create a branch off `main`. Do not push to `main`.
- Keep a PR to one change.
- Fill in the PR template. Say what you ran.
- A PR needs one approving review before it is merged, and open review comments must be resolved.

## Commit messages

Short, imperative, usually with a prefix, as in the history: `feat: ...`, `fix: ...`, `docs: ...`, `refactor: ...`, `chore: ...`.

Do not commit `.venv`, `__pycache__`, or large new result files unless the PR is about results.
