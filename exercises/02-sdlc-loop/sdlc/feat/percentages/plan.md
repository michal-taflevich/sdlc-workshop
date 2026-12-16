# Plan: Percentages and a winner

Spec: [spec.md](spec.md)

## Approach

Two vertical slices. Each one adds one pure function to `poll/core.py` (tests first in
`tests/test_core.py`) and shows its result in `app.py`, so the app is usable and visibly
better after each task.

- **`poll/core.py`** gets two functions, shaped like the existing `tally()`:
  - `percentages(poll) -> list[tuple[str, int]]`: `(option, whole percent)` in creation
    order.
  - `leaders(poll) -> list[str]`: the options with the highest count, in creation order;
    `[]` when there are no votes.
  - Rounding is done with integer arithmetic, `(200 * votes + total) // (2 * total)`,
    which rounds halves up exactly. No `round()` (it rounds halves to even) and no floats
    (`12.5` can land just under or over the half).
  - Both functions only read the poll; they return new lists and never mutate it.
- **`app.py`** stays thin: under the existing `st.bar_chart`, one `st.markdown` line per
  option, built from `tally`, `percentages` and `leaders`. Formatting the line (the
  `votes`/`vote` wording, the `·`, the ` 🏆`) is presentation and stays in the view; the
  rules (shares, rounding, who leads) live in core.
- **`tests/test_app.py`** gets one wiring check per task, not logic tests.
- Nothing changes in `poll/store.py`, the bar chart, or the `N votes so far` caption.

## Tasks

### Task 1: Show each option's percentage under the chart

- Acceptance criteria:
  - `percentages()` returns whole percentages, halves rounded up, never adjusted to sum
    to 100, in creation order, without changing the poll (spec #1, #2, #3, #6, #7).
  - Zero votes gives `0` for every option (spec #4, percentage half).
  - The app shows `<option> — <n> votes · <p>%` per option under the chart, `1 vote`
    in the singular; chart and caption unchanged (spec #8 without 🏆, #9).
- Test that proves it:
  - `tests/test_core.py`: 3/3/1 → 43/43/14; 1 of 8 → 13; 1/1/1 → 33/33/33;
    1/1/6 → 13/13/75; zero votes → all 0; creation order kept when a later option
    leads; input poll unchanged.
  - `tests/test_app.py`: after one vote for Sushi in Pizza/Sushi, the page shows
    `Pizza — 0 votes · 0%` and `Sushi — 1 vote · 100%`, and the existing caption
    assertion still passes.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`, `tests/test_app.py`

### Task 2: Mark the leader(s) with 🏆

- Acceptance criteria:
  - `leaders()` returns every option with the highest count, in creation order: one
    option when alone at the top, all of them on a tie, `[]` with zero votes, without
    changing the poll (spec #4, #5, #6, #7).
  - The app appends ` 🏆` to the line of each leader and to no other line; no 🏆 at
    zero votes (spec #8).
- Test that proves it:
  - `tests/test_core.py`: single leader; two-way tie; all-way tie; only one option has
    votes; zero votes → `[]`; creation order on a tie; input poll unchanged.
  - `tests/test_app.py`: after one vote for Sushi, the Sushi line ends with `🏆` and the
    Pizza line doesn't; before any vote, no line has `🏆`.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`, `tests/test_app.py`

### Checkpoint: after Task 2

- `uv run python -m pytest -q` and `uv run python -m ruff check .` both pass.
- Run the app by hand: create a poll, vote, see percentages and 🏆 move as votes come in.

### Task 3: List results from the most votes to the fewest

Added after the spec was revised on 2026-12-16.

- Acceptance criteria: a new pure `ranking()` returns `(option, votes)` sorted by votes,
  highest first; equal counts keep creation order; the poll is unchanged (spec #6, #7).
  The app's results list follows that order; the bar chart is unchanged (spec #9).
- Test that proves it: `tests/test_core.py`: sorted by votes; ties and zero votes keep
  creation order; input unchanged. `tests/test_app.py`: after a vote for the second
  option, its line comes first.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`, `tests/test_app.py`

### Task 4: Show percentage and 🏆 above each bar

Added after the spec was revised on 2026-12-16. Replaces the results list of tasks 1-3.

- Acceptance criteria: an Altair chart with bars in creation order, names horizontal,
  `<p>%` (plus 🏆 for leaders) above each bar (spec #6, #8, #9); no list under the chart
  (spec #10); `ranking()` and its tests removed.
- Test that proves it: `tests/test_app.py` reads the chart sent to the page: labels for zero
  votes and for a tie, data order, horizontal axis, no list. Placement is checked by hand
  in a browser.
- Files: `app.py`, `tests/test_app.py`, `poll/core.py`, `tests/test_core.py`

### Task 5: Bring the list back, with vote counts only

Added after the spec was revised on 2026-12-16.

- Acceptance criteria: `ranking()` returns `(option, votes)`, most votes first, equal counts
  in creation order, poll unchanged (spec #7, #11). Under the chart, one line per option,
  `<option> — <n> votes`, `1 vote` in the singular, no percentage or 🏆 (spec #10).
- Test that proves it: `tests/test_core.py` for `ranking()`; `tests/test_app.py` for the lines.
- Files: `poll/core.py`, `tests/test_core.py`, `app.py`, `tests/test_app.py`

## Risks

- **Rounding by float or `round()`.** Halves would round to even or drift (1 of 8 → 12).
  Caught by the 1-of-8 test; avoided by integer arithmetic.
- **Division by zero on a new poll.** Caught by the zero-votes tests in both tasks.
- **Smoke test indexes shift.** `test_app.py` reads `app.caption[0]`; adding the list as
  captions would break it. The list uses `st.markdown`, and the existing caption test
  stays as it is.
- **Markdown formatting in option names.** An option like `*Pizza*` would render
  italic in `st.markdown`. Cosmetic only, dummy data; noted, not fixed in this feature.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16 after 5 questions
- [x] /sdlc:plan: 2 tasks
- [x] /sdlc:build: tasks 1-4 done
- [x] /sdlc:test: rerun for task 4, list tests replaced by chart tests
- [ ] /sdlc:review
- [ ] /sdlc:code-simplify

## Test evidence

- 2026-12-16 20:00 · task 1 RED · `uv run python -m pytest tests/test_core.py -q` → 1 error: `ImportError: cannot import name 'percentages'` (expected)
- 2026-12-16 20:00 · task 1 GREEN core · `uv run python -m pytest tests/test_core.py -q` → 18 passed
- 2026-12-16 20:01 · task 1 RED app · `uv run python -m pytest tests/test_app.py -q` → 1 failed (`test_results_list_shows_votes_and_percentages`, line not on page), 2 passed (expected)
- 2026-12-16 20:01 · task 1 GREEN · `uv run python -m pytest -q` → 25 passed; `uv run python -m ruff check .` → B905 `zip()` without `strict=` in `app.py:39`
- 2026-12-16 20:01 · task 1 GREEN · added `strict=True`; `uv run python -m pytest -q` → 25 passed; `uv run python -m ruff check .` → All checks passed!

- 2026-12-16 20:05 · task 2 RED · `uv run python -m pytest tests/test_core.py -q` → 1 error: `ImportError: cannot import name 'leaders'` (expected)
- 2026-12-16 20:06 · task 2 GREEN core · `uv run python -m pytest tests/test_core.py -q` → 24 passed
- 2026-12-16 20:06 · task 2 RED app · `uv run python -m pytest tests/test_app.py -q` → 1 failed (`test_results_list_marks_the_leader_with_a_trophy`), 3 passed (expected)
- 2026-12-16 20:06 · task 2 GREEN · `uv run python -m pytest -q` → 32 passed; `uv run python -m ruff check .` → All checks passed! (the task 1 app assertion for the Sushi line now expects 🏆, per spec #8)
- 2026-12-16 20:10 · task 3 RED · `uv run python -m pytest tests/test_core.py -q` → 1 collection error, `ranking` not yet defined; `uv run python -m pytest tests/test_app.py -q` → 1 failed (`test_results_list_is_sorted_by_votes`), 4 passed (expected)
- 2026-12-16 20:10 · task 3 GREEN · `uv run python -m pytest -q` → 37 passed; `uv run python -m ruff check .` → E501 line too long in `app.py:43`
- 2026-12-16 20:11 · task 3 GREEN · shortened the line; `uv run python -m pytest -q` → 37 passed; `uv run python -m ruff check .` → All checks passed!
- 2026-12-16 20:14 · test gap pass · `uv run python -m pytest -q` → 39 passed; `uv run python -m ruff check .` → All checks passed!
- 2026-12-16 20:14 · test gap pass · mutation check on a scratch copy of `app.py`: one tied leader, wrong plural, unsorted list, no chart, sorted chart → all 5 caught
- 2026-12-16 20:20 · task 4 RED · `uv run python -m pytest -q` → 4 failed (the new chart tests), 30 passed (expected)
- 2026-12-16 20:20 · task 4 GREEN · `uv run python -m pytest -q` → 34 passed; `uv run python -m ruff check .` → All checks passed!
- 2026-12-16 20:20 · task 4 browser check · labels drawn black, unreadable on the dark theme; added a failing colour assertion → 1 failed, 33 passed (RED), set `color="#808495"` → 34 passed; ruff E501 in `app.py:51`
- 2026-12-16 20:21 · task 4 GREEN · line split; `uv run python -m pytest -q` → 34 passed; `uv run python -m ruff check .` → All checks passed!; browser (dark theme, seeded poll 3/3/1/0): names horizontal, 43% 🏆, 43% 🏆, 14%, 0% above the bars
- 2026-12-16 20:29 · review fixes 1-5 · `uv run python -m pytest -q` → 34 passed; `uv run python -m ruff check .` → All checks passed!; browser, seeded poll with long names: light theme (1000px) and dark theme (375px) show wrapped names and blue labels
