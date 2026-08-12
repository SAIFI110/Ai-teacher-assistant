import uuid

import requests
import streamlit as st


# ============================================================
# CONFIG
# ============================================================

API_URL = "http://localhost:8000"


st.set_page_config(
    page_title="AI Teacher Assistant",
    page_icon="🎓",
    layout="wide",
)


# ============================================================
# SESSION STATE
# ============================================================

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_state" not in st.session_state:
    st.session_state.last_state = None


# ============================================================
# HELPER FUNCTIONS
# ============================================================


def get_ai_message(state):
    """
    Extract the latest AI message from LangGraph state.
    """

    messages = state.get("messages", [])

    for message in reversed(messages):

        # LangChain message object
        if hasattr(message, "type"):

            if message.type == "ai":
                return message.content

        # Dictionary message
        elif isinstance(message, dict):

            if message.get("type") == "ai":
                return message.get("content", "")

    return None


def get_pending_node(state):
    """
    Get the currently pending graph node from API response.
    """

    pending = state.get("pending", [])

    if pending:
        return pending[0]

    return None

def get_pending_interrupt(state):
    """
    Extract interrupt payload if available.

    This is useful for displaying LO choices.
    """

    interrupts = state.get("__interrupt__", [])

    if not interrupts:
        return None

    interrupt_data = interrupts[0]

    # Depending on LangGraph serialization
    if hasattr(interrupt_data, "value"):
        return interrupt_data.value

    if isinstance(interrupt_data, dict):
        return interrupt_data.get("value", interrupt_data)

    return None


def display_question(question, index):
    """
    Display one assessment question.
    """

    st.markdown(f"### Question {index}")

    if question.get("domain"):
        st.caption(
            f"Domain: {question['domain']}"
        )

    if question.get("subdomain"):
        st.caption(
            f"Subdomain: {question['subdomain']}"
        )

    if question.get("learning_outcome"):
        st.caption(
            "Learning Outcome: "
            f"{question['learning_outcome']}"
        )

    question_text = question.get(
        "question",
        "",
    )

    if question_text:
        st.markdown(
            f"**{question_text}**"
        )

    options = question.get(
        "options",
        [],
    )

    if options:

        for option in options:
            st.markdown(
                f"- {option}"
            )

    with st.expander("Answer"):

        st.write(
            question.get(
                "answer",
                "",
            )
        )

        explanation = question.get(
            "explanation"
        )

        if explanation:
            st.write(explanation)


def display_assessment(assessment):
    """
    Display generated assessment.
    """

    if not assessment:
        return

    st.markdown("---")

    st.markdown(
        f"## 📄 "
        f"{assessment.get('title', 'Assessment')}"
    )

    topic = assessment.get(
        "topic",
        "",
    )

    assessment_type = assessment.get(
        "assessment_type",
        "",
    )

    if topic:
        st.caption(
            f"Topic: {topic}"
        )

    if assessment_type:
        st.caption(
            f"Type: {assessment_type}"
        )

    questions = assessment.get(
        "assessment",
        [],
    )

    for index, question in enumerate(
        questions,
        start=1,
    ):

        display_question(
            question,
            index,
        )

        st.markdown("---")


# ============================================================
# API FUNCTIONS
# ============================================================


def send_chat(message):
    """
    Send a message to /chat.

    /chat handles:
    1. New conversation
    2. Greeting
    3. Assessment request
    4. LO selection after interrupt
    """

    payload = {
        "thread_id": st.session_state.thread_id,
        "message": message,
    }

    response = requests.post(
        f"{API_URL}/chat",
        json=payload,
        timeout=180,
    )

    response.raise_for_status()

    return response.json()


def send_resume(
    approval_status,
    feedback="",
):
    """
    Resume assessment approval/revision.
    """

    payload = {
        "thread_id": st.session_state.thread_id,
        "approval_status": approval_status,
        "feedback": feedback,
    }

    response = requests.post(
        f"{API_URL}/resume",
        json=payload,
        timeout=180,
    )

    response.raise_for_status()

    return response.json()


# ============================================================
# SIDEBAR
# ============================================================


with st.sidebar:

    st.title("🎓 AI Teacher Assistant")

    st.caption(
        "Curriculum-aligned assessment assistant"
    )

    st.markdown("---")

    st.subheader("Session")

    st.code(
        st.session_state.thread_id
    )

    if st.button(
        "➕ New Conversation",
        use_container_width=True,
    ):

        st.session_state.thread_id = (
            str(uuid.uuid4())
        )

        st.session_state.messages = []

        st.session_state.last_state = None

        st.rerun()


# ============================================================
# HEADER
# ============================================================


st.title("AI Teacher Assistant")

st.caption(
    "Ask questions, create curriculum-aligned "
    "assessments, and refine them with teacher feedback."
)


# ============================================================
# CHAT HISTORY
# ============================================================


for message in st.session_state.messages:

    with st.chat_message(
        message["role"]
    ):

        if message["type"] == "text":

            st.markdown(
                message["content"]
            )

        elif message["type"] == "assessment":

            display_assessment(
                message["assessment"]
            )


# ============================================================
# CURRENT GRAPH STATE
# ============================================================


state = st.session_state.last_state

interrupt = None

if state:
    interrupt = state.get("interrupt")

     # =====================================================
     # LEARNING OUTCOME SELECTION
     # =====================================================

if interrupt:

    if interrupt.get("type") == "learning_outcome_selection":

        st.markdown("---")
        st.subheader("📚 Select Learning Outcomes")

        st.info(
            interrupt.get("message")
        )

        learning_outcomes = interrupt.get(
            "learning_outcomes",
            []
        )

        selected = []

        for index, lo in enumerate(
            learning_outcomes,
            start=1,
        ):

            if st.checkbox(
                f"{index}. {lo}",
                key=f"lo_{index}",
            ):
                selected.append(str(index))

        if st.button(
            "Continue",
            use_container_width=True,
        ):

            if not selected:

                st.warning(
                    "Please select at least one LO."
                )

            else:

                selection = " ".join(selected)

                result = send_chat(
                    selection
                )

                st.session_state.last_state = (
                    result
                )

                st.rerun()


# ============================================================
# ASSESSMENT APPROVAL
# ============================================================


if state:

    assessment = state.get(
        "assessment",
        {},
    )

    pending_node = get_pending_node(state)

    if (
        assessment
        and pending_node == "assessment_approval"
    ):

        st.markdown("---")

        st.subheader(
            "👨‍🏫 Teacher Review"
        )

        st.info(
            "Please review the assessment. "
            "You can approve it or request changes."
        )

        col1, col2 = st.columns(2)

        # ----------------------------------------------------
        # APPROVE
        # ----------------------------------------------------

        with col1:

            if st.button(
                "✅ Approve Assessment",
                use_container_width=True,
            ):

                with st.spinner(
                    "Finalizing assessment..."
                ):

                    try:

                        result = send_resume(
                            approval_status="approved"
                        )

                        st.session_state.last_state = (
                            result
                        )

                        st.rerun()

                    except Exception as e:

                        st.error(
                            f"Error: {e}"
                        )

        # ----------------------------------------------------
        # REVISION
        # ----------------------------------------------------

        with col2:

            feedback = st.text_area(
                "What should be changed?",
                placeholder=(
                    "Example: Change Question 2 "
                    "to a more conceptual question."
                ),
                key="revision_feedback",
            )

            if st.button(
                "🔄 Request Revision",
                use_container_width=True,
            ):

                if not feedback.strip():

                    st.warning(
                        "Please describe what you want changed."
                    )

                else:

                    with st.spinner(
                        "Revising assessment..."
                    ):

                        try:

                            result = send_resume(
                                approval_status=(
                                    "needs_revision"
                                ),
                                feedback=feedback,
                            )

                            st.session_state.last_state = (
                                result
                            )

                            st.rerun()

                        except Exception as e:

                            st.error(
                                f"Error: {e}"
                            )


# ============================================================
# FINAL SUMMARY
# ============================================================


if state:

    summary = state.get(
        "summary"
    )

    if summary:

        st.markdown("---")

        st.subheader(
            "📝 Summary"
        )

        st.markdown(summary)


# ============================================================
# FINAL OUTPUT
# ============================================================


if state:

    final_output = state.get(
        "final_output",
        {},
    )

    if final_output:

        markdown = final_output.get(
            "markdown"
        )

        if markdown:

            st.markdown("---")

            st.subheader(
                "📋 Final Assessment"
            )

            st.markdown(markdown)


# ============================================================
# CHAT INPUT
# ============================================================


prompt = st.chat_input(
    "Ask me something or create an assessment..."
)


if prompt:

    # --------------------------------------------------------
    # Display teacher message
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "type": "text",
            "content": prompt,
        }
    )

    with st.chat_message("user"):

        st.markdown(prompt)

    # --------------------------------------------------------
    # Backend request
    # --------------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner(
            "Thinking..."
        ):

            try:

                result = send_chat(prompt)

                st.session_state.last_state = (
                    result
                )

                # ------------------------------------------------
                # AI RESPONSE
                # ------------------------------------------------

                ai_response = get_ai_message(
                    result
                )

                if ai_response:

                    st.markdown(
                        ai_response
                    )

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "type": "text",
                            "content": ai_response,
                        }
                    )

                # ------------------------------------------------
                # ASSESSMENT
                # ------------------------------------------------

                assessment = result.get(
                    "assessment",
                    {},
                )

                if assessment:

                    display_assessment(
                        assessment
                    )

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "type": "assessment",
                            "assessment": assessment,
                        }
                    )

                # ------------------------------------------------
                # ERROR
                # ------------------------------------------------

                error = result.get(
                    "error"
                )

                if error:

                    st.error(error)

                st.rerun()

            except requests.exceptions.RequestException as e:

                st.error(
                    f"Backend request failed: {e}"
                )

            except Exception as e:

                st.error(
                    f"Unexpected error: {e}"
                )