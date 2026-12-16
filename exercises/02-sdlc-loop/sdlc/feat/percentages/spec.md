# Spec: Percentages and a winner

Status: Approved (2026-12-16)

## Objective

While a poll is live, everyone looking at it sees each option's share of the vote as a whole
percentage (like `43%`) and which option is leading, marked with 🏆. Today the page only
shows a bar chart of raw counts and a total, so you have to work out shares and the leader
yourself.

## Scope

In scope:
- A pure function in `poll/core.py` that gives each option's percentage of the vote.
- A pure function in `poll/core.py` that gives the leading option(s).
- A results list in `app.py`, under the existing bar chart: one line per option with its
  votes, its percentage and 🏆 for the leader(s), sorted from the highest share to the lowest.
- Tests first in `tests/test_core.py` for every rule below, and a wiring check in
  `tests/test_app.py`.

Out of scope:
- Re-ordering the bar chart (only the results list is sorted).
- Closing a poll or showing a "final" result (that is feature #2 in `FEATURES.md`).
- Decimal percentages.
- Changing the bar chart itself, or the existing `N votes so far` caption.
- Changing how the poll is stored (`poll/store.py`).

## Success criteria

1. Given a poll with votes, each option's percentage is `votes / total * 100` rounded to a
   whole number, halves rounded up. Example: Pizza 3, Sushi 3, Salad 1 → 43, 43, 14.
2. Halves round up, not to the nearest even number: 1 vote of 8 → `13`, never `12`.
3. Percentages are never adjusted to force a 100% total: 1, 1, 1 → 33, 33, 33 (99%), and
   1, 1, 6 → 13, 13, 75 (101%).
4. Given a poll with zero votes, every option's percentage is 0 and there is no leader.
5. Given a poll with votes, the leaders are every option with the highest vote count: one
   option when it is alone at the top, all of them when several share it.
6. The results list is ordered by vote count, highest first (so also by percentage), and
   re-orders as votes come in. Options with equal votes keep the order they were created
   in; with zero votes the list is in creation order. Example: Pizza 1, Sushi 3, Salad 1
   → Sushi, Pizza, Salad.
7. Computing percentages or leaders leaves the input poll unchanged.
8. In the app, under the bar chart, each option shows as one line,
   `<option> — <n> votes · <p>%`, followed by ` 🏆` for each leader. One vote reads
   `1 vote`. Example: `Pizza — 3 votes · 43% 🏆`.
9. The bar chart and the `N votes so far` caption look and behave as before.

## Edge cases and decisions

| Case | Decision | Why |
|---|---|---|
| Rounding | Whole numbers, halves round up (12.5 → 13) | Whole numbers are easy to read; Python's `round()` rounds halves to even (12.5 → 12), which would surprise people |
| Shares don't add up to 100 | Show them as rounded (99% or 101% is fine) | Fair: every number is right on its own, and equal options never get different shares. 100% is the usual case, not a rule |
| Zero votes | Every option shows `0%`, no 🏆 | Nobody voted, so there is no winner; no division by zero |
| Tie for the lead | 🏆 on every option with the highest count | No arbitrary pick; one simple rule covers two-, three- and all-way ties |
| Only one option has votes | That option gets 🏆 | Follows from the "highest count" rule |
| Result order | Highest vote count first, live | Changed after trying the app: seeing the ranking matters more than rows staying put |
| Equal votes | Creation order among themselves | No arbitrary pick, and rows only move when the counts differ |
| Where it shows | A list under the existing bar chart | Keeps the chart's picture and adds exact numbers; `st.bar_chart` can't easily label bars |
| `1 vote` vs `1 votes` in the new list | Singular for exactly one | Reads correctly; the existing caption is left as is (out of scope) |
| Unknown or invalid input | No new validation | Functions take a `Poll` built by `create_poll`/`vote`, which already guarantee its shape |

## Open questions

- None.

## Decisions

- No ADR: none of these decisions has a trade-off big enough to record beyond the table above.
