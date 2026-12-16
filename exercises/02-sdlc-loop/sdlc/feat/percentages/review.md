# Review: Percentages and a winner

Reviewed 2026-12-16 by the `code-reviewer` agent in a fresh context: `main...feat/percentages`.
34 tests passed and ruff was clean at review time.

| # | Severity | Where | Finding | Fix | Status |
|---|---|---|---|---|---|
| 1 | Important | `app.py:47` | Long option names are cut off, and on a narrow screen some are not drawn (spec #8) | `labelOverlap=False` and wrap names onto lines with `labelExpr`; assert it in the app test | fixed |
| 2 | Important | `tests/test_app.py:82` | No test checks which columns the bars plot (spec #9) | Assert the `x` and `y` fields of both chart layers | fixed |
| 3 | Important | `pyproject.toml:12` | `app.py` imports `altair`, which is only installed through Streamlit | Declare `altair>=5` and refresh `uv.lock` | fixed |
| 4 | Important | `pyproject.toml:12` | `streamlit>=1.30` is likely too low for `width="stretch"` (not checked against an old release) | Raise the floor to the release that added it | fixed |
| 5 | Suggestion | `app.py:52` | The grey label is below WCAG AA contrast on the light theme (calculated, not viewed) | Pick the colour by theme, or accept and note it | fixed |
| 6 | Suggestion | `sdlc/feat/percentages/plan.md` | Approach, risks and the task count still describe the removed results list | Update the plan text | fixed |
