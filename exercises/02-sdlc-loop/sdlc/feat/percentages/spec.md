# Spec: Percentages and a winner

Status: Approved (2026-12-16)

## Objective

While a poll is live, everyone looking at it reads, right on the chart, each option's name,
its share of the vote as a whole percentage (like `43%`) and which option is leading,
marked with 🏆.

## Scope

In scope:
- A pure function in `poll/core.py` that gives each option's percentage of the vote.
- A pure function in `poll/core.py` that gives the leading option(s).
- The bar chart in `app.py`: option names written horizontally under the bars, and above
  each bar its percentage and 🏆 for the leader(s).
- A results list in `app.py`, under the chart, sorted from the most votes to the fewest.
- Tests first for every rule below, and a wiring check in `tests/test_app.py`.

Out of scope:
- Sorting the chart (bars stay in the order the options were created).
- Closing a poll or showing a "final" result (that is feature #2 in `FEATURES.md`).
- Decimal percentages.
- Changing the existing `N votes so far` caption.
- Changing how the poll is stored (`poll/store.py`).
- New dependencies (the chart library that ships with Streamlit is enough).

## Success criteria

1. Given a poll with votes, each option's percentage is `votes / total * 100` rounded to a
   whole number, halves rounded up. Example: Pizza 3, Sushi 3, Salad 1 → 43, 43, 14.
2. Halves round up, not to the nearest even number: 1 vote of 8 → `13`, never `12`.
3. Percentages are never adjusted to force a 100% total: 1, 1, 1 → 33, 33, 33 (99%), and
   1, 1, 6 → 13, 13, 75 (101%).
4. Given a poll with zero votes, every option's percentage is 0 and there is no leader.
5. Given a poll with votes, the leaders are every option with the highest vote count: one
   option when it is alone at the top, all of them when several share it.
6. The bars are in the order the options were created, and do not move as votes come in.
7. Computing percentages or leaders leaves the input poll unchanged.
8. Under each bar is the option name, written horizontally. Just above the top of each bar
   is `<p>%`, followed by ` 🏆` for each leader. Example: `43% 🏆` above the Pizza bar.
   A bar with no votes shows `0%` just above the baseline.
9. Bar heights are still the vote counts, and the `N votes so far` caption is unchanged.
10. Under the chart, each option also shows as one line, `<option> — <n> votes`. One vote
    reads `1 vote`. Example: `Pizza — 3 votes`. The percentage and 🏆 are only on the chart,
    so nothing is written twice.
11. The list is ordered by vote count, highest first, and re-orders as votes come in.
    Options with equal votes keep the order they were created in. The bars do not move.

## Edge cases and decisions

| Case | Decision | Why |
|---|---|---|
| Rounding | Whole numbers, halves round up (12.5 → 13) | Whole numbers are easy to read; Python's `round()` rounds halves to even (12.5 → 12), which would surprise people |
| Shares don't add up to 100 | Show them as rounded (99% or 101% is fine) | Fair: every number is right on its own, and equal options never get different shares. 100% is the usual case, not a rule |
| Zero votes | Every bar shows `0%`, no 🏆 | Nobody voted, so there is no winner; no division by zero |
| Tie for the lead | 🏆 on every option with the highest count | No arbitrary pick; one simple rule covers two-, three- and all-way ties |
| Only one option has votes | That option gets 🏆 | Follows from the "highest count" rule |
| Where it shows | Above each bar; the name stays under it | Changed after trying the app: the number sits on the bar it describes |
| Results list | Back under the chart, most votes first | Wanted next to the chart: it shows the vote counts and the ranking, without repeating the percentage or 🏆 |
| Bar order | Creation order | Bars would jump around while people vote; 🏆 already shows the leader |
| Unknown or invalid input | No new validation | Functions take a `Poll` built by `create_poll`/`vote`, which already guarantee its shape |

## Open questions

- None.

## Decisions

- No ADR: none of these decisions has a trade-off big enough to record beyond the table above.
