"""A smoke test of the Streamlit view. Logic is tested in test_core.py; this only checks
that the UI is wired to it."""

import json
from pathlib import Path

import pyarrow.ipc
import pytest
from streamlit.testing.v1 import AppTest

from poll import store

APP = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.fixture(autouse=True)
def poll_file(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DEFAULT_PATH", tmp_path / "poll.json")


def run_app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_create_a_poll_then_vote():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    assert app.subheader[0].value == "Lunch?"

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    assert store.load()["votes"] == {"Pizza": 0, "Sushi": 1}
    assert "1 votes so far" in app.caption[0].value


def test_invalid_poll_shows_an_error():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza")
    app.button[0].click().run()

    assert "two options" in app.error[0].value
    assert store.load() is None


def create_and_vote(options, choices=()):
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("\n".join(options))
    app.button[0].click().run()
    for choice in choices:
        app.radio[0].set_value(choice)
        app.button[0].click().run()
    return app


def chart(app):
    """The chart's spec and its rows, read from what Streamlit sends to the page."""
    proto = app.get("vega_lite_chart")[0].proto
    rows = pyarrow.ipc.open_stream(proto.datasets[0].data.data).read_pandas()
    return json.loads(proto.spec), rows[["Option", "Votes", "Label"]].values.tolist()


def test_chart_labels_every_bar_with_zero_percent_before_any_vote():
    _, rows = chart(create_and_vote(["Pizza", "Sushi"]))

    assert rows == [["Pizza", 0, "0%"], ["Sushi", 0, "0%"]]


def test_chart_labels_show_percentages_and_a_trophy_on_every_leader():
    app = create_and_vote(["Pizza", "Sushi", "Salad"], ["Salad", "Salad", "Sushi", "Sushi"])

    _, rows = chart(app)

    assert rows == [["Pizza", 0, "0%"], ["Sushi", 2, "50% 🏆"], ["Salad", 2, "50% 🏆"]]


def test_chart_writes_names_horizontally_and_the_label_above_each_bar():
    spec, _ = chart(create_and_vote(["Pizza", "Sushi"], ["Sushi"]))

    bars, labels = spec["layer"]
    assert bars["mark"]["type"] == "bar"
    assert labels["mark"]["type"] == "text"
    assert labels["mark"]["baseline"] == "bottom"
    assert labels["encoding"]["text"]["field"] == "Label"
    # The labels share the bars' blue, so they can be read (default black cannot, on dark).
    assert labels["mark"]["color"] == bars["mark"]["color"] == "#83c9ff"
    for layer in (bars, labels):
        # Bar heights are the vote counts.
        assert layer["encoding"]["x"]["field"] == "Option"
        assert layer["encoding"]["y"]["field"] == "Votes"
        assert layer["encoding"]["x"]["axis"]["labelAngle"] == 0
        assert layer["encoding"]["x"]["sort"] is None
        # Long names wrap instead of being cut off or hidden.
        assert layer["encoding"]["x"]["axis"]["labelOverlap"] is False
        assert layer["encoding"]["x"]["axis"]["labelExpr"] == "split(datum.label, ' ')"


def list_lines(app):
    lines = [element.value for element in app.markdown if " — " in element.value]
    # Each name is direction-isolated, so a Hebrew name does not swap places with the count.
    assert all(line.startswith("\u2068") and "\u2069 — " in line for line in lines)
    return [line.replace("\u2068", "").replace("\u2069", "") for line in lines]


def test_list_under_the_chart_shows_vote_counts_only():
    app = create_and_vote(["Pizza", "Sushi"], ["Sushi"])

    assert list_lines(app) == ["Sushi — 1 vote", "Pizza — 0 votes"]


def test_list_is_sorted_by_votes_and_ties_keep_creation_order():
    app = create_and_vote(["Pizza", "Sushi", "Salad"], ["Salad", "Salad", "Sushi", "Sushi"])

    assert list_lines(app) == ["Sushi — 2 votes", "Salad — 2 votes", "Pizza — 0 votes"]
    kinds = [element.type for element in app.main.children.values()]
    chart_at = kinds.index("vega_lite_chart")
    assert kinds[chart_at + 1 : chart_at + 5] == ["markdown"] * 3 + ["caption"]
