"""Poll logic as plain functions over plain data.

Nothing here touches files or Streamlit. That's what makes it easy to test: every
function takes a poll and returns a value or a new poll.
"""

from __future__ import annotations

from typing import TypedDict


class Poll(TypedDict):
    question: str
    options: list[str]
    votes: dict[str, int]


def create_poll(question: str, options: list[str]) -> Poll:
    """Return a new poll with zero votes. Surrounding whitespace and blank options are dropped."""
    question = question.strip()
    cleaned = [option.strip() for option in options if option.strip()]
    if not question:
        raise ValueError("A poll needs a question.")
    if len(cleaned) < 2:
        raise ValueError("A poll needs at least two options.")
    if len(set(cleaned)) != len(cleaned):
        raise ValueError("Options must be unique.")
    return {"question": question, "options": cleaned, "votes": {option: 0 for option in cleaned}}


def vote(poll: Poll, option: str) -> Poll:
    """Return a copy of the poll with one more vote for `option`."""
    if option not in poll["votes"]:
        raise ValueError(f"Unknown option: {option!r}")
    votes = {**poll["votes"], option: poll["votes"][option] + 1}
    return {**poll, "votes": votes}


def tally(poll: Poll) -> list[tuple[str, int]]:
    """Vote counts per option, in the order the options were created."""
    return [(option, poll["votes"][option]) for option in poll["options"]]


def total_votes(poll: Poll) -> int:
    return sum(poll["votes"].values())


def percentages(poll: Poll) -> list[tuple[str, int]]:
    """Each option's whole-number share of the vote, in the order the options were created.

    Halves round up (12.5 -> 13). Shares are not adjusted to add up to 100, and a poll with
    no votes gives 0 for every option.
    """
    total = total_votes(poll)
    if total == 0:
        return [(option, 0) for option in poll["options"]]
    # Integer form of floor(100 * count / total + 0.5): exact, unlike round() or floats.
    return [(option, (200 * count + total) // (2 * total)) for option, count in tally(poll)]


def leaders(poll: Poll) -> list[str]:
    """The options with the most votes, in the order the options were created.

    Every option tied at the top is a leader. A poll with no votes has no leader.
    """
    if total_votes(poll) == 0:
        return []
    top = max(poll["votes"].values())
    return [option for option, count in tally(poll) if count == top]


def ranking(poll: Poll) -> list[tuple[str, int]]:
    """Vote counts per option, most votes first. Equal counts keep their creation order."""
    return sorted(tally(poll), key=lambda item: item[1], reverse=True)
