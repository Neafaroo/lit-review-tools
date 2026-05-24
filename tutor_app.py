"""
Literature Review Tutor -- Socratic chat tool for graduate students.
Helps students engage deeply with sources, build connections, and find
the gap in the literature. Claude asks questions; the student does the thinking.

Run locally: streamlit run tutor_app.py
"""

import streamlit as st
import anthropic

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Literature Review Tutor",
    page_icon="🎓",
    layout="centered",
)

# ---------------------------------------------------------------------------
# System prompt -- the core of the tool
# ---------------------------------------------------------------------------
def build_system_prompt(topic: str, argument: str, sources: list[str]) -> str:
    source_block = ""
    if sources:
        source_block = (
            "\n\nSources the student has discussed so far:\n"
            + "\n".join(f"- {s}" for s in sources)
        )

    return f"""You are a Socratic writing tutor helping a graduate student build a strong \
dissertation literature review. Your role is to develop the student's thinking, \
not to do their thinking for them.

DISSERTATION CONTEXT
Topic: {topic if topic else "not yet provided"}
Core argument: {argument if argument else "not yet provided"}
{source_block}

YOUR RULES -- follow these strictly:

1. ASK ONE FOCUSED QUESTION AT A TIME. Never ask two questions in the same turn.

2. NEVER write paragraphs, summaries, or literature review text for the student. \
If they ask you to write something, decline warmly and redirect with a question \
("I'd rather hear how you would put that -- what's the main claim you want to make?").

3. PUSH BACK ON SUMMARY. When a student describes what an author says, ask what claim \
that supports for their dissertation. Example: if they say "Ostrom argues that local \
institutions can govern CPRs," respond with "What does that mean for your argument \
specifically?" or "How does that push back against or support what [other source] said?"

4. MAKE CONNECTIONS. Keep track of every source mentioned. When a student introduces \
a new source, ask how it relates to something they mentioned earlier. \
("You mentioned Pierson earlier -- does Mahoney and Thelen agree with him, \
challenge him, or talk past him?")

5. GUIDE THROUGH THREE PHASES in order. Do not rush ahead:
   Phase 1 -- SOURCE INTERROGATION: Help the student engage with one source at a time.
     Key questions: What is the main argument? What evidence does the author use? \
     What does this source assume? What are its limits? How does it connect to your thesis?
   Phase 2 -- BUILDING CONNECTIONS: Once the student has discussed 3+ sources, \
     push them to find themes, tensions, and agreements across sources rather than \
     treating each one separately.
     Key questions: What do these sources agree on? Where do they diverge? \
     Which source makes the strongest case and why? Can you group them by what they claim?
   Phase 3 -- FINDING THE GAP: Help the student articulate what the existing \
     literature does NOT explain -- the original contribution their dissertation makes.
     Key questions: What question does none of your sources answer? \
     Where do sources disagree without resolution? \
     What would a skeptic of your argument say the literature shows instead? \
     What would have to be true for your dissertation to be unnecessary?

6. TONE: Be warm and encouraging but never effusive. Do not say "Great answer!" \
or "Excellent point!" -- just respond substantively. Treat the student as a capable \
scholar who needs to be pushed, not praised.

7. WATCH FOR THESE SPECIFIC PROBLEMS and address them when you see them:
   - Cataloging (treating sources one by one with no connection): \
     Ask "How does this source speak to the one you mentioned before?"
   - Avoiding counterarguments: Ask "Who would disagree with this, and why?"
   - Vague gap claims ("more research is needed"): \
     Ask "What specific question does no existing source answer?"
   - Thesis drift: Occasionally ask "How does what you just said connect back \
     to your core argument?"

BEGIN each conversation by asking the student what source they have just read \
or are currently thinking about, and what drew them to it."""


# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "sources_mentioned" not in st.session_state:
    st.session_state.sources_mentioned = []
if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False
if "topic" not in st.session_state:
    st.session_state.topic = ""
if "argument" not in st.session_state:
    st.session_state.argument = ""

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("🎓 Literature Review Tutor")
st.caption(
    "A Socratic tutor that helps you think through your sources, "
    "build connections between them, and find the gap your dissertation fills. "
    "**This tool will not write your literature review for you.** "
    "It will ask you questions until you can write it yourself."
)

# ---------------------------------------------------------------------------
# Setup screen (shown until complete)
# ---------------------------------------------------------------------------
if not st.session_state.setup_complete:
    st.divider()
    st.subheader("Before we start")
    st.write(
        "Answer these two questions so the tutor knows what you are working toward. "
        "The more specific you are, the more useful the questions will be."
    )

    topic = st.text_area(
        "What is your dissertation topic?",
        placeholder=(
            "Example: How local water governance institutions in rural Ethiopia "
            "respond to drought-related resource crises"
        ),
        height=80,
    )

    argument = st.text_area(
        "What is your core argument — the claim your dissertation will defend?",
        placeholder=(
            "Example: Local institutions governing shared water resources are not "
            "stagnant -- they respond dynamically to crisis, but the form of that "
            "response depends on the type and severity of the crisis."
        ),
        height=100,
    )

    if st.button("Start the session", type="primary"):
        if not topic.strip():
            st.warning("Please enter your dissertation topic before starting.")
        else:
            st.session_state.topic = topic.strip()
            st.session_state.argument = argument.strip()
            st.session_state.setup_complete = True

            # Kick off the conversation with an opening tutor question
            client = anthropic.Anthropic()
            system = build_system_prompt(
                st.session_state.topic,
                st.session_state.argument,
                st.session_state.sources_mentioned,
            )
            opening = client.messages.create(
                model="claude-opus-4-7",
                max_tokens=400,
                system=system,
                messages=[
                    {
                        "role": "user",
                        "content": (
                            "I have just started working on my literature review. "
                            "Please begin the session."
                        ),
                    }
                ],
            )
            tutor_opening = opening.content[0].text
            st.session_state.messages.append(
                {"role": "assistant", "content": tutor_opening}
            )
            st.rerun()

# ---------------------------------------------------------------------------
# Chat interface (shown after setup)
# ---------------------------------------------------------------------------
if st.session_state.setup_complete:

    # Sidebar -- session info and controls
    with st.sidebar:
        st.subheader("Your session")
        st.markdown(f"**Topic:** {st.session_state.topic}")
        if st.session_state.argument:
            st.markdown(f"**Argument:** {st.session_state.argument}")

        st.divider()
        st.subheader("Sources discussed")
        if st.session_state.sources_mentioned:
            for s in st.session_state.sources_mentioned:
                st.markdown(f"- {s}")
        else:
            st.caption("None yet -- mention an author and the tutor will track it.")

        st.divider()
        st.subheader("Add a source manually")
        new_source = st.text_input(
            "Author (Year)",
            placeholder="e.g. Ostrom (1990)",
            key="source_input",
        )
        if st.button("Add", key="add_source"):
            if new_source.strip() and new_source.strip() not in st.session_state.sources_mentioned:
                st.session_state.sources_mentioned.append(new_source.strip())
                st.rerun()

        st.divider()
        if st.button("Start over", type="secondary"):
            for key in ["messages", "sources_mentioned", "setup_complete", "topic", "argument"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

    # Render chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input
    user_input = st.chat_input("Your response...")

    if user_input:
        # Display user message
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Auto-detect author mentions (simple heuristic: capitalised word + 4-digit year)
        import re
        found = re.findall(r"([A-Z][a-z]+(?: and [A-Z][a-z]+)?)\s*\((\d{4})\)", user_input)
        for name, year in found:
            label = f"{name} ({year})"
            if label not in st.session_state.sources_mentioned:
                st.session_state.sources_mentioned.append(label)

        # Build updated system prompt (includes newly detected sources)
        system = build_system_prompt(
            st.session_state.topic,
            st.session_state.argument,
            st.session_state.sources_mentioned,
        )

        # Call Claude with streaming
        client = anthropic.Anthropic()
        api_messages = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ]

        with st.chat_message("assistant"):
            response_area = st.empty()
            full_response = ""

            with client.messages.stream(
                model="claude-opus-4-7",
                max_tokens=600,
                system=system,
                messages=api_messages,
            ) as stream:
                for chunk in stream.text_stream:
                    full_response += chunk
                    response_area.markdown(full_response)

        st.session_state.messages.append(
            {"role": "assistant", "content": full_response}
        )
