import streamlit as st

from palmsense import llm, storage
from palmsense.ui import disclaimer, empty_state, hero, page_link_to, pill, result_banner, section

SUGGESTIONS = [
    "What does my heart line traditionally represent?",
    "What differences are visible between my left and right palms?",
    "What does palmistry say about my career?",
    "Can you explain my life line in more detail?",
    "What are the traditional interpretations of my financial prospects?",
]


def render():
    hero("Assistant", "Ask PalmSense",
         "Ask follow-up questions about your reading. The assistant only uses the features detected in "
         "your photos, your report and the curated palmistry knowledge base.")
    if not st.session_state.get("auth_user"):
        result_banner("warn", "Sign in required",
                      "Ask PalmSense is available for signed-in accounts. Guest mode only supports a limited reading preview.")
        page_link_to("auth", "Sign in or create account")
        return
    rd = st.session_state.get("reading")
    if not rd:
        empty_state("No reading", "No palm reading in this session yet",
                    "Analyse both palms on the Palm Reading page first. Ask PalmSense uses those features as context.")
        page_link_to("reading", "Go to Palm Reading")
        return
    if not rd.get("report"):
        with st.spinner("Preparing your reading as chat context…"):
            rd["report"] = llm.generate_report(rd["left"]["features"], rd["right"]["features"], rd["differences"])

    context = {"left": rd["left"]["features"], "right": rd["right"]["features"],
               "differences": rd["differences"], "report": rd["report"]["markdown"]}
    history = st.session_state.setdefault("chat_history", [])

    disclaimer(llm.DISCLAIMER)

    section("Suggested questions", "Select one to ask instantly, or type your own below.")
    clicked = None
    for start in range(0, len(SUGGESTIONS), 3):
        row = SUGGESTIONS[start:start + 3]
        cols = st.columns(3)
        for c, q in zip(cols, row):
            if c.button(q, width="stretch", key=f"sugg_{start}_{q[:12]}"):
                clicked = q

    section("Conversation")
    if not history:
        empty_state("Ready", "Start the conversation",
                    "Ask about your heart line, career, relationships or how your two hands differ.")

    for msg in history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("source"):
                st.markdown(pill(msg["source"], "ai"), unsafe_allow_html=True)

    question = st.chat_input("Ask about your palm lines, career, relationships…") or clicked
    if question:
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Thinking…"):
                res = llm.chat(question, history, context)
            st.markdown(res["answer"])
            st.markdown(pill(res["source"], "ai"), unsafe_allow_html=True)
        history.append({"role": "user", "content": question})
        history.append({"role": "assistant", "content": res["answer"], "source": res["source"]})
        uid = st.session_state.get("auth_user", "unknown")
        storage.save_chat(uid, question, res["answer"], res["source"])
        storage.log_activity(
            uid,
            "chat_question",
            question[:120],
            role=st.session_state.get("auth_role", "user"),
        )

    if history and st.button("Clear conversation"):
        st.session_state["chat_history"] = []
        st.rerun()