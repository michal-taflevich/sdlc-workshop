"""A smoke test of the Streamlit view. Logic is tested in test_core.py; this only checks
that the UI is wired to it."""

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


def test_results_list_shows_votes_and_percentages():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    lines = [element.value for element in app.markdown]
    assert "Pizza — 0 votes · 0%" in lines
    assert "Sushi — 1 vote · 100% 🏆" in lines


def test_results_list_marks_the_leader_with_a_trophy():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    assert not any("🏆" in element.value for element in app.markdown)

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    lines = [element.value for element in app.markdown]
    assert "Pizza — 0 votes · 0%" in lines
    assert "Sushi — 1 vote · 100% 🏆" in lines


def test_results_list_is_sorted_by_votes():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()

    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    lines = [element.value for element in app.markdown if " · " in element.value]
    assert [line.split(" — ")[0] for line in lines] == ["Sushi", "Pizza"]


def result_lines(app):
    return [element.value for element in app.markdown if " · " in element.value]


def test_results_list_handles_ties_and_plurals_and_reorders():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi\nSalad")
    app.button[0].click().run()

    assert [line.split(" — ")[0] for line in result_lines(app)] == ["Pizza", "Sushi", "Salad"]

    for choice in ["Salad", "Salad", "Sushi", "Sushi"]:
        app.radio[0].set_value(choice)
        app.button[0].click().run()

    assert result_lines(app) == [
        "Sushi — 2 votes · 50% 🏆",
        "Salad — 2 votes · 50% 🏆",
        "Pizza — 0 votes · 0%",
    ]


def test_results_list_sits_under_an_unchanged_bar_chart():
    app = run_app()
    app.text_input[0].input("Lunch?")
    app.text_area[0].input("Pizza\nSushi")
    app.button[0].click().run()
    app.radio[0].set_value("Sushi")
    app.button[0].click().run()

    kinds = [element.type for element in app.main.children.values()]
    chart = kinds.index("vega_lite_chart")
    assert kinds[chart + 1 : chart + 4] == ["markdown", "markdown", "caption"]

    # Streamlit internals: the data sent to the chart, still in creation order.
    data = app.get("vega_lite_chart")[0].proto.datasets[0].data.data
    sent = pyarrow.ipc.open_stream(data).read_pandas()
    assert sent[["Option", "Votes"]].values.tolist() == [["Pizza", 0], ["Sushi", 1]]
