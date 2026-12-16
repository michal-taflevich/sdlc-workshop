import pytest

from poll.core import create_poll, leaders, percentages, ranking, tally, total_votes, vote


def make_poll():
    return create_poll("Lunch?", ["Pizza", "Sushi", "Salad"])


def test_create_poll_starts_with_zero_votes():
    poll = make_poll()

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi", "Salad"]
    assert poll["votes"] == {"Pizza": 0, "Sushi": 0, "Salad": 0}


def test_create_poll_trims_whitespace_and_drops_blank_options():
    poll = create_poll("  Lunch?  ", [" Pizza ", "", "   ", "Sushi"])

    assert poll["question"] == "Lunch?"
    assert poll["options"] == ["Pizza", "Sushi"]


def test_create_poll_needs_a_question():
    with pytest.raises(ValueError, match="question"):
        create_poll("   ", ["Pizza", "Sushi"])


def test_create_poll_needs_two_options():
    with pytest.raises(ValueError, match="two options"):
        create_poll("Lunch?", ["Pizza", ""])


def test_create_poll_rejects_duplicate_options():
    with pytest.raises(ValueError, match="unique"):
        create_poll("Lunch?", ["Pizza", "Pizza"])


def test_vote_adds_one_vote_to_the_option():
    poll = vote(make_poll(), "Sushi")

    assert poll["votes"]["Sushi"] == 1
    assert poll["votes"]["Pizza"] == 0


def test_vote_leaves_the_original_poll_unchanged():
    original = make_poll()

    vote(original, "Pizza")

    assert original["votes"]["Pizza"] == 0


def test_vote_for_an_unknown_option_raises():
    with pytest.raises(ValueError, match="Unknown option"):
        vote(make_poll(), "Burgers")


def test_tally_keeps_the_order_options_were_created_in():
    poll = vote(vote(make_poll(), "Salad"), "Salad")

    assert tally(poll) == [("Pizza", 0), ("Sushi", 0), ("Salad", 2)]


def test_total_votes_counts_every_vote():
    poll = vote(vote(vote(make_poll(), "Pizza"), "Sushi"), "Pizza")

    assert total_votes(poll) == 3


def test_total_votes_is_zero_for_a_new_poll():
    assert total_votes(make_poll()) == 0


def poll_with_votes(counts):
    """A poll whose options are the keys of `counts`, with that many votes each."""
    poll = create_poll("Lunch?", list(counts))
    for option, count in counts.items():
        for _ in range(count):
            poll = vote(poll, option)
    return poll


def test_percentages_are_whole_numbers_of_the_total():
    poll = poll_with_votes({"Pizza": 3, "Sushi": 3, "Salad": 1})

    assert percentages(poll) == [("Pizza", 43), ("Sushi", 43), ("Salad", 14)]


def test_percentages_round_halves_up():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 7})

    assert percentages(poll) == [("Pizza", 13), ("Sushi", 88)]


def test_percentages_are_not_adjusted_when_they_sum_to_99():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 1, "Salad": 1})

    assert percentages(poll) == [("Pizza", 33), ("Sushi", 33), ("Salad", 33)]


def test_percentages_are_not_adjusted_when_they_sum_to_101():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 1, "Salad": 6})

    assert percentages(poll) == [("Pizza", 13), ("Sushi", 13), ("Salad", 75)]


def test_percentages_are_all_zero_with_no_votes():
    assert percentages(make_poll()) == [("Pizza", 0), ("Sushi", 0), ("Salad", 0)]


def test_percentages_keep_the_order_options_were_created_in():
    poll = poll_with_votes({"Pizza": 0, "Sushi": 1, "Salad": 3})

    assert [option for option, _ in percentages(poll)] == ["Pizza", "Sushi", "Salad"]


def test_percentages_leave_the_poll_unchanged():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 2})
    before = {**poll, "options": list(poll["options"]), "votes": dict(poll["votes"])}

    percentages(poll)

    assert poll == before


def test_leaders_is_the_option_with_the_most_votes():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 3, "Salad": 2})

    assert leaders(poll) == ["Sushi"]


def test_leaders_includes_every_option_tied_at_the_top_in_creation_order():
    poll = poll_with_votes({"Pizza": 3, "Sushi": 1, "Salad": 3})

    assert leaders(poll) == ["Pizza", "Salad"]


def test_leaders_is_every_option_when_all_are_tied():
    poll = poll_with_votes({"Pizza": 2, "Sushi": 2, "Salad": 2})

    assert leaders(poll) == ["Pizza", "Sushi", "Salad"]


def test_leaders_is_the_only_option_with_votes():
    poll = poll_with_votes({"Pizza": 0, "Sushi": 0, "Salad": 1})

    assert leaders(poll) == ["Salad"]


def test_leaders_is_empty_with_no_votes():
    assert leaders(make_poll()) == []


def test_leaders_leaves_the_poll_unchanged():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 2})
    before = {**poll, "options": list(poll["options"]), "votes": dict(poll["votes"])}

    leaders(poll)

    assert poll == before


def test_ranking_lists_the_most_voted_option_first():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 3, "Salad": 2})

    assert ranking(poll) == [("Sushi", 3), ("Salad", 2), ("Pizza", 1)]


def test_ranking_keeps_creation_order_between_equal_counts():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 3, "Salad": 1})

    assert ranking(poll) == [("Sushi", 3), ("Pizza", 1), ("Salad", 1)]


def test_ranking_is_creation_order_with_no_votes():
    assert ranking(make_poll()) == [("Pizza", 0), ("Sushi", 0), ("Salad", 0)]


def test_ranking_leaves_the_poll_unchanged():
    poll = poll_with_votes({"Pizza": 1, "Sushi": 2})
    before = {**poll, "options": list(poll["options"]), "votes": dict(poll["votes"])}

    ranking(poll)

    assert poll == before
