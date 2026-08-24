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
    """Return the latest AI message from graph state."""

    if not state:
        return None

    messages = state.get("messages", [])

    for message in reversed(messages):

        if hasattr(message, "type"):

            if message.type == "ai":
                return message.content

        elif isinstance(message, dict):

            if message.get("type") == "ai":
                return message.get("content", "")

    return None


def get_pending_node(state):
    """Return the first pending LangGraph node."""

    if not state:
        return None

    pending = state.get("pending", [])

    if pending:
        return pending[0]

    return None

def get_pending_interrupt(state):
    """Return normalized interrupt payload."""

    if not state:
        return None

    interrupts = state.get("__interrupt__", [])

    if not interrupts:
        return None

    interrupt = interrupts[0]

    if isinstance(interrupt, dict):
        return interrupt

    if hasattr(interrupt, "value"):

        value = interrupt.value

        if isinstance(value, dict):
            return value

    return None


def normalize_response(result):
    """
    Normalize FastAPI response into the format
    expected by the Streamlit UI.

    Backend returns:

        pending
        interrupt

    Streamlit internally uses:

        __pending__
        __interrupt__
    """

    if not result:
        return {}

    state = dict(result)

    # --------------------------------------------------------
    # Pending
    # --------------------------------------------------------

    pending = result.get("pending")

    if pending is None:
        pending = result.get("__pending__", [])

    if pending is None:
        pending = []

    state["__pending__"] = list(pending)

    # --------------------------------------------------------
    # Interrupt
    # --------------------------------------------------------

    interrupt_data = result.get("interrupt")

    if interrupt_data is None:

        existing_interrupt = result.get(
            "__interrupt__",
            []
        )

        if existing_interrupt:

            interrupt_data = existing_interrupt[0]

    if interrupt_data:

        state["__interrupt__"] = [
            interrupt_data
        ]

    else:

        state["__interrupt__"] = []

    return state


# ============================================================
# API FUNCTIONS
# ============================================================

def send_chat(message):
    """Send message to FastAPI /chat."""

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
    """Send assessment approval/revision to FastAPI."""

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
# ASSESSMENT DISPLAY
# ============================================================

def display_question(question, index):
    """Display a single assessment question."""

    st.markdown(
        f"### Question {index}"
    )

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
    """Display generated assessment."""

    if not assessment:
        return

    st.markdown("---")

    st.markdown(
        f"## 📄 {assessment.get('title', 'Assessment')}"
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
# SIDEBAR
# ============================================================

with st.sidebar:

    st.title(
        "AI Teacher Assistant"
    )

    st.caption(
        "Curriculum-aligned assessment assistant"
    )

    st.markdown("---")

    st.subheader("Session")

    st.code(
        st.session_state.thread_id
    )

    if st.button(
        "New Conversation",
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

st.title(
    "AI Teacher Assistant"
)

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
# CURRENT STATE
# ============================================================

state = st.session_state.last_state

pending_node = get_pending_node(state)

interrupt_data = get_pending_interrupt(state)


# ============================================================
# DEBUG
# ============================================================

with st.expander(
    "🔧 Debug Graph State",
    expanded=False,
):

    st.write(
        "DEBUG PENDING NODE:",
        pending_node,
    )

    st.write(
        "DEBUG INTERRUPT:",
        interrupt_data,
    )

    st.json(
        state if state else {}
    )


# ============================================================
# LEARNING OUTCOME SELECTION
# ============================================================

if (
    pending_node == "lo_decision"
    and interrupt_data
):

    st.markdown("---")

    st.subheader(
        "🎯 Select Learning Outcomes"
    )

    message = interrupt_data.get(
        "message",
        "Please select the learning outcomes.",
    )

    st.info(message)

    learning_outcomes = interrupt_data.get(
        "learning_outcomes",
        [],
    )

    if learning_outcomes:

        for index, learning_outcome in enumerate(
            learning_outcomes,
            start=1,
        ):

            st.markdown(
                f"**{index}.** {learning_outcome}"
            )

    st.caption(
        "Enter one or multiple outcome numbers."
    )

    lo_selection = st.text_input(
        "Learning Outcome Selection",
        placeholder="Example: 3,4",
        key="lo_selection",
    )

    if st.button(
        "▶️ Continue with Selected Outcomes",
        use_container_width=True,
        key="lo_continue_button",
    ):

        if not lo_selection.strip():

            st.warning(
                "Please select at least one learning outcome."
            )

        else:

            with st.spinner(
                "Processing selected learning outcomes..."
            ):
            

                try:

                    result = send_chat(
                        lo_selection.strip()
                    )

                    # --------------------------------------------
                    # IMPORTANT:
                    # Save backend response BEFORE rerun
                    # --------------------------------------------

                    state = normalize_response(
                        result
                    )

                    st.session_state.last_state = state

                    st.rerun()

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Backend request failed: {e}"
                    )

                except Exception as e:

                    st.error(
                        f"Unexpected error: {e}"
                    )

    # --------------------------------------------------------
    # IMPORTANT
    #
    # Do not render normal chat input while graph is waiting
    # for LO selection.
    # --------------------------------------------------------

    st.stop()


# ============================================================
# ASSESSMENT REQUIREMENTS
# ============================================================

if (
    pending_node == "assessment_requirements"
    and interrupt_data
):

    st.markdown("---")

    st.subheader(
        "📝 Configure Assessment"
    )

    message = interrupt_data.get(
        "message",
        "Please provide the assessment requirements.",
    )

    st.info(message)

    # --------------------------------------------------------
    # Selected Learning Outcomes
    # --------------------------------------------------------

    selected_los = interrupt_data.get(
        "selected_learning_outcomes",
        [],
    )

    if selected_los:

        st.markdown(
            "### 🎯 Selected Learning Outcomes"
        )

        for index, learning_outcome in enumerate(
            selected_los,
            start=1,
        ):

            st.markdown(
                f"**{index}.** {learning_outcome}"
            )

    st.markdown("---")

    # --------------------------------------------------------
    # Assessment Type
    # --------------------------------------------------------

    assessment_type = st.selectbox(
        "Assessment Type",
        [
            "MCQs",
            "Short Questions",
        ],
        key="assessment_type_input",
    )

    # --------------------------------------------------------
    # Number of Questions
    # --------------------------------------------------------

    number_of_questions = st.number_input(
        "Number of Questions",
        min_value=1,
        max_value=50,
        value=5,
        step=1,
        key="number_of_questions_input",
    )

    # --------------------------------------------------------
    # Difficulty
    # --------------------------------------------------------

    difficulty = st.selectbox(
        "Difficulty",
        [
            "Easy",
            "Medium",
            "Hard",
        ],
        key="difficulty_input",
    )

    # --------------------------------------------------------
    # Continue
    # --------------------------------------------------------

    if st.button(
        "▶️ Generate Assessment",
        use_container_width=True,
        key="requirements_continue_button",
    ):

        # Natural-language message is sent to the existing
        # backend exactly through /chat.
        requirements_message = (
            f"Assessment type is {assessment_type}, "
            f"number of questions is {number_of_questions}, "
            f"and difficulty is {difficulty}."
        )

        with st.spinner(
            "Processing assessment requirements..."
        ):

            try:

                result = send_chat(
                    requirements_message
                )

                # --------------------------------------------
                # Save new graph state
                # --------------------------------------------

                state = normalize_response(
                    result
                )

                st.session_state.last_state = state

                st.rerun()

            except requests.exceptions.RequestException as e:

                st.error(
                    f"Backend request failed: {e}"
                )

            except Exception as e:

                st.error(
                    f"Unexpected error: {e}"
                )

    # --------------------------------------------------------
    # IMPORTANT
    #
    # Graph is waiting for assessment requirements.
    # Normal chat input MUST NOT appear.
    # --------------------------------------------------------

    st.stop()


# ============================================================
# DISPLAY GENERATED ASSESSMENT
# ============================================================

if state:

    assessment = state.get(
        "assessment",
        {},
    )

    if assessment:

        display_assessment(
            assessment
        )


# ============================================================
# ASSESSMENT APPROVAL / REVISION
# ============================================================

if pending_node == "assessment_approval":

    st.markdown("---")

    st.subheader(
        "👨‍🏫 Review Assessment"
    )

    st.info(
        "Please review the generated assessment. "
        "You can approve it or request a revision."
    )

    col1, col2 = st.columns(2)

    # --------------------------------------------------------
    # APPROVE
    # --------------------------------------------------------

    with col1:

        if st.button(
            "✅ Approve Assessment",
            use_container_width=True,
            key="approve_assessment",
        ):

            with st.spinner(
                "Finalizing assessment..."
            ):

                try:

                    result = send_resume(
                        approval_status="approved"
                    )

                    state = normalize_response(
                        result
                    )

                    st.session_state.last_state = state

                    st.rerun()

                except requests.exceptions.RequestException as e:

                    st.error(
                        f"Backend request failed: {e}"
                    )

                except Exception as e:

                    st.error(
                        f"Error: {e}"
                    )

    # --------------------------------------------------------
    # REVISION
    # --------------------------------------------------------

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
            key="request_revision",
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
                            approval_status="needs_revision",
                            feedback=feedback,
                        )

                        state = normalize_response(
                            result
                        )

                        st.session_state.last_state = state

                        st.rerun()

                    except requests.exceptions.RequestException as e:

                        st.error(
                            f"Backend request failed: {e}"
                        )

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

        st.markdown(
            summary
        )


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

            st.markdown(
                markdown
            )


# ============================================================
# NORMAL CHAT INPUT
# ============================================================

# At this point these are the only states where normal chat
# input should be allowed.

pending_node = get_pending_node(
    st.session_state.last_state
)

if pending_node not in (
    "lo_decision",
    "assessment_requirements",
    "assessment_approval",
):

    prompt = st.chat_input(
        "Ask me something or create an assessment..."
    )

else:

    prompt = None


# ============================================================
# PROCESS NORMAL USER MESSAGE
# ============================================================

if prompt:

    # --------------------------------------------------------
    # Display user message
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

        with st.spinner("Thinking..."):

            try:

                result = send_chat(
                    prompt
                )

                state = normalize_response(
                    result
                )

                st.session_state.last_state = state

                # --------------------------------------------
                # AI response
                # --------------------------------------------

                ai_response = get_ai_message(state)


                pending_node = get_pending_node(state)
                if (
                    ai_response
                    and pending_node not in (
                    "lo_decision",
                    "assessment_requirements",
                    "assessment_approval",
    )
):                   
                    st.markdown(ai_response)
                    st.session_state.messages.append(
        {
            "role": "assistant",
            "type": "text",
            "content": ai_response,
        }
    )


                # --------------------------------------------
                # Assessment
                # --------------------------------------------

                assessment = state.get(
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

                # --------------------------------------------
                # Error
                # --------------------------------------------

                error = state.get(
                    "error"
                )

                if error:

                    st.error(error)

                # --------------------------------------------
                # IMPORTANT
                # --------------------------------------------

                st.rerun()

            except requests.exceptions.RequestException as e:

                st.error(
                    f"Backend request failed: {e}"
                )

            except Exception as e:

                st.error(
                    f"Unexpected error: {e}"
                )