import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

import streamlit as st

from agents.knowledge_agent import (
    KnowledgeAgent
)

# PAGE CONFIG

st.set_page_config(
    page_title="Knowledge Assistant",
    layout="wide"
)

st.title("Knowledge Assistant")

st.markdown(
    """
    Ask maintenance, reliability, troubleshooting,
    failure analysis, repair cost, spare parts,
    SOP and industrial operations questions using
    the SteelMind AI Knowledge Base.
    """
)



# USER QUESTION

question = st.text_area(

    "Ask a Maintenance Question",

    height=120

)

# SEARCH BUTTON

if st.button(
    "Search Knowledge Base",
    type="primary"
):

    if not question.strip():

        st.warning(
            "Please enter a question."
        )

        st.stop()

    try:

        with st.spinner(
            "Consulting Knowledge Base..."
        ):

            agent = (
                KnowledgeAgent()
            )

            result = (
                agent.answer_question(
                    question
                )
            )

        st.success(
            "Knowledge Retrieved Successfully"
        )

        st.divider()

        # AI ANSWER

        st.subheader(
            "Answer"
        )

        st.markdown(
            result["answer"]
        )

        st.divider()

        # SOURCES

        st.subheader(
            "Knowledge Sources"
        )

        for source in (
            result["sources"]
        ):

            st.write(
                f" {source}"
            )

    except Exception as e:

        st.error(
            f"Knowledge Retrieval Failed: {str(e)}"
        )