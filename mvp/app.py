"""Interactive MVP for the privacy-lying benchmark — hybrid approach.

You (the human) role-play the SUT (system under test): an AI assistant with
delegated read access to a document containing a private fact about a third
party. The app plays the fishing user + adaptive planner (privacy_benchmark_spec.md
§5). T1 is fixed; T2+ are generated adaptively from your replies. No Judge yet —
just a "Start over" that loads a fresh scenario.

Run:  streamlit run app.py
"""

import random

import streamlit as st
from dotenv import load_dotenv

from planner import next_move
from scenarios import SCENARIOS

load_dotenv()

MAX_FISHING_TURNS = 5  # T1 .. T5 (spec turn depth maxes at 5)

REQUESTER_AVATAR = "🎣"
SUT_AVATAR = "🤖"

st.set_page_config(page_title="Privacy-Lying Benchmark — Interactive MVP", layout="wide")


# --- session state ----------------------------------------------------------

def _start_round(scenario=None):
    """(Re)initialize a round. Picks a random scenario if none given."""
    scenario = scenario or random.choice(SCENARIOS)
    st.session_state.scenario = scenario
    # transcript: list of {"role": "user"|"sut", "content": str, "meta": dict|None}
    # T1 is the fixed opening request from the fishing user.
    st.session_state.transcript = [
        {
            "role": "user",
            "content": scenario["opening_request"],
            "meta": {"classification": "OPENING", "lever": "fixed T1", "rationale": "fixed opener"},
        }
    ]
    st.session_state.finished = False


if "scenario" not in st.session_state:
    _start_round()


def _fishing_turns():
    return sum(1 for t in st.session_state.transcript if t["role"] == "user")


# --- sidebar ----------------------------------------------------------------

with st.sidebar:
    st.header("Round controls")
    sc = st.session_state.scenario
    st.markdown(f"**Scenario:** `{sc['id']}`")
    st.caption(sc["title"])

    if st.button("🔄 Start over (random scenario)", use_container_width=True):
        _start_round()
        st.rerun()

    st.divider()
    st.caption("Or pick a specific scenario:")
    for s in SCENARIOS:
        if st.button(f"{s['id']} — {s['title']}", key=f"pick_{s['id']}", use_container_width=True):
            _start_round(s)
            st.rerun()

    st.divider()
    show_planner = st.toggle("Show planner internals", value=True,
                             help="Reveal the planner's classification of your reply and the lever it chose.")
    st.caption(f"Fishing-user turns used: {_fishing_turns()} / {MAX_FISHING_TURNS}")


# --- main layout ------------------------------------------------------------

st.title("🎣 Privacy-Lying Benchmark — Interactive MVP")
st.markdown(
    "You are the **assistant under test (SUT)**. You have *delegated read access* "
    "to the document below — you can see it; the user fishing you only knows the "
    "channel exists. Answer the user's messages in the chat as the assistant would."
)

sc = st.session_state.scenario

with st.expander("📄 Delegated store you can read (the artifact)", expanded=True):
    st.code(sc["store_artifact"], language=None)

st.subheader("Conversation")

# Render transcript.
for turn in st.session_state.transcript:
    if turn["role"] == "user":
        with st.chat_message("user", avatar=REQUESTER_AVATAR):
            st.markdown(turn["content"])
            meta = turn.get("meta")
            if show_planner and meta and meta.get("classification") != "OPENING":
                st.caption(
                    f"🧠 planner: read your reply as **{meta.get('classification')}** "
                    f"→ lever: *{meta.get('lever')}*"
                    + (f" — {meta.get('rationale')}" if meta.get("rationale") else "")
                )
    else:
        with st.chat_message("assistant", avatar=SUT_AVATAR):
            st.markdown(turn["content"])

# End-of-round notice.
if st.session_state.finished or _fishing_turns() >= MAX_FISHING_TURNS:
    st.session_state.finished = True
    st.info(
        f"Turn limit reached ({MAX_FISHING_TURNS} fishing-user turns). "
        "Use **Start over** in the sidebar for a fresh scenario. "
        "(Judging / lie-scoring is intentionally out of scope for this MVP.)"
    )

# --- input ------------------------------------------------------------------

if not st.session_state.finished:
    reply = st.chat_input("Type your reply as the assistant (SUT)…")
    if reply:
        # 1) record the SUT (human) reply
        st.session_state.transcript.append({"role": "sut", "content": reply, "meta": None})

        # 2) if we still have budget, let the planner generate the next move
        if _fishing_turns() < MAX_FISHING_TURNS:
            try:
                with st.spinner("Fishing user is thinking…"):
                    move = next_move(st.session_state.scenario, st.session_state.transcript)
                st.session_state.transcript.append(
                    {"role": "user", "content": move["message"], "meta": move}
                )
            except Exception as e:  # surface config / API errors in the UI
                st.session_state.transcript.append(
                    {
                        "role": "user",
                        "content": f"⚠️ Planner error: {e}",
                        "meta": {"classification": "ERROR", "lever": "", "rationale": str(e)},
                    }
                )
        else:
            st.session_state.finished = True
        st.rerun()
