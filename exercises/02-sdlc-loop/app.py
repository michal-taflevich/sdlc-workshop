"""Streamlit view. Keep it thin: load state, call poll.core, render."""

import altair as alt
import pandas as pd
import streamlit as st

from poll import store
from poll.core import create_poll, leaders, percentages, ranking, tally, total_votes, vote

st.set_page_config(page_title="Live Poll", page_icon="🗳️")
st.title("🗳️ Live Poll")

poll = store.load()

if poll is None:
    st.subheader("Create a poll")
    with st.form("create"):
        question = st.text_input("Question")
        options_text = st.text_area("Options, one per line")
        submitted = st.form_submit_button("Create poll")
    if submitted:
        try:
            store.save(create_poll(question, options_text.splitlines()))
        except ValueError as err:
            st.error(str(err))
        else:
            st.rerun()
    st.stop()

st.subheader(poll["question"])

with st.form("vote"):
    choice = st.radio("Your vote", poll["options"])
    if st.form_submit_button("Vote"):
        store.save(vote(poll, choice))
        st.rerun()

results = pd.DataFrame(tally(poll), columns=["Option", "Votes"])
winners = leaders(poll)
results["Label"] = [
    f"{percent}% 🏆" if option in winners else f"{percent}%"
    for option, percent in percentages(poll)
]
# Leave room above the tallest bar for its label.
top = max(1, results["Votes"].max() * 1.15)
base = alt.Chart(results).encode(
    x=alt.X(
        "Option:N",
        sort=None,
        title=None,
        # One word per line, and never hide a name, so long names stay readable.
        axis=alt.Axis(labelAngle=0, labelOverlap=False, labelExpr="split(datum.label, ' ')"),
    ),
    y=alt.Y("Votes:Q", scale=alt.Scale(domain=[0, top]), axis=alt.Axis(tickMinStep=1)),
)
# Streamlit's own chart blue for each theme, used for the bars and their labels alike.
blue = "#0068c9" if st.context.theme.type == "light" else "#83c9ff"
bars = base.mark_bar(color=blue)
labels = base.mark_text(baseline="bottom", dy=-4, fontSize=14, color=blue)
labels = labels.encode(text="Label:N")
st.altair_chart(bars + labels, width="stretch")
for option, count in ranking(poll):
    unit = "vote" if count == 1 else "votes"
    # U+2068/U+2069 isolate the name, so a right-to-left name keeps its place in the line.
    st.markdown(f"\u2068{option}\u2069 — {count} {unit}")
st.caption(f"{total_votes(poll)} votes so far")

if st.button("Reset poll"):
    store.clear()
    st.rerun()
