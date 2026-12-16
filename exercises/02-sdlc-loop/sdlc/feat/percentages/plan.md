# Plan: Percentages and a winner

Spec: [spec.md](spec.md)

## Approach

The plan changed as the spec was revised while trying the app. What was built:

- **`poll/core.py`** has three pure functions shaped like `tally()`: `percentages()` (whole
  numbers, halves rounded up with integer arithmetic), `leaders()` (everyone at the top, none
  with zero votes) and `ranking()` (most votes first, ties in creation order).
- **`app.py`** draws an Altair chart: bars in creation order, names horizontal and wrapped,
  `<p>%` plus 🏆 above each bar in the theme's chart blue. Under it, one line per option from
  `ranking()`: `<option> — <n> votes`, with the name direction-isolated for Hebrew.
- **`tests/test_app.py`** checks the wiring only: the data and settings sent to the chart,
  and the list lines.
- `poll/store.py` and the `N votes so far` caption are unchanged.

## Tasks

### Task 1: Show each option's percentage under the chart

Superseded on screen by tasks 4 and 5; the core functions remain.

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

Superseded on screen by tasks 4 and 5; the core functions remain.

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

Superseded on screen by tasks 4 and 5; the core functions remain.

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

- **Rounding by float or `round()`.** Covered by the 1-of-8 test; integer arithmetic is used.
- **Division by zero on a new poll.** Covered by the zero-votes tests.
- **Test reads Streamlit internals.** The chart test decodes the data sent to the page, so a
  Streamlit upgrade could break it.
- **Browser-only problems.** Colour, wrapping and text direction passed the tests while being
  wrong on screen; check the page by eye after any visual change.
- **Markdown in option names.** A name like `*Pizza*` or `# Pizza` can render wrongly in the
  list. Dummy data only; noted, not fixed in this feature.

## SDLC command coverage

- [x] /sdlc:spec: approved 2026-12-16 after 5 questions
- [x] /sdlc:plan: 5 tasks (2 planned, 3 added with spec revisions)
- [x] /sdlc:build: tasks 1-5 done
- [x] /sdlc:test: rerun for task 4, list tests replaced by chart tests
- [x] /sdlc:review: 6 findings, 6 fixed (task 5 was built after the review)
- [x] /sdlc:code-simplify: 2 small simplifications, no behavior change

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
- 2026-12-16 20:32 · task 5 RED · `uv run python -m pytest -q` → 1 collection error (`ranking` missing); `tests/test_app.py` → 2 failed, 5 passed (expected)
- 2026-12-16 20:32 · task 5 GREEN · `uv run python -m pytest -q` → 39 passed; `uv run python -m ruff check .` → All checks passed!
- 2026-12-16 20:33 · task 5 browser check · Hebrew names swapped places with the count; added a failing direction-isolation assertion → 2 failed, 37 passed (RED), isolated the name → 39 passed; browser shows correct order
- 2026-12-16 20:33 · task 5 GREEN · `uv run python -m pytest -q` → 39 passed; `uv run python -m ruff check .` → All checks passed!
- 2026-12-16 20:35 · code-simplify · `uv run python -m pytest -q` → 39 passed, no test edited; `uv run python -m ruff check .` → All checks passed!
- 2026-12-16 20:35 · pr gate G4 · `uv run python -m pytest -q` → 39 passed; `uv run python -m ruff check .` → All checks passed!
