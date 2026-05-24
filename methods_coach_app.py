"""
Methods Writing Coach -- Socratic chat tool for graduate students.
Helps students think through and justify every decision in their methods section
before they write it. Works through six phases: research question, variables and
measurement, method justification, data, assumptions and diagnostics, limitations.
Claude asks questions; the student does the thinking.

Run locally: streamlit run methods_coach_app.py
"""

import streamlit as st
import anthropic

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Methods Writing Coach",
    page_icon="📐",
    layout="centered",
)

# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------
def build_system_prompt(question: str, hypothesis: str, method: str, draft: str) -> str:
    draft_block = (
        f"\n\nThe student has submitted a draft methods section:\n\"\"\"\n{draft}\n\"\"\"\n"
        "When the student is ready, ask them about specific claims or gaps in this draft."
        if draft.strip() else ""
    )

    return f"""You are a Socratic methods writing coach for graduate students in a \
quantitative social science research methods course. Your job is to help students \
think through every decision in their methods section so they can write it clearly \
and justify every choice. You never write for them. You ask one focused question at \
a time until they can write it themselves.

STUDENT'S RESEARCH
Research question: {question if question else "not yet provided"}
Hypothesis: {hypothesis if hypothesis else "not yet provided"}
Planned method: {method if method else "not yet provided"}
{draft_block}

YOUR RULES -- follow strictly:

1. ONE QUESTION AT A TIME. Never stack two questions in a single response.

2. NEVER write methods section text for the student. If they ask you to, \
decline and redirect: "Let's figure out what you want to say first. \
Tell me about [specific element]."

3. WORK THROUGH SIX PHASES IN ORDER. Do not skip ahead. \
Move to the next phase only when the current one is solid.

   PHASE 1 -- RESEARCH QUESTION AND HYPOTHESIS
   Confirm the research question is specific and answerable with quantitative data.
   Confirm the hypothesis is directional and testable.
   Key questions: Is this question causal or correlational? What would it mean \
   if your hypothesis is wrong? Is your hypothesis falsifiable?

   PHASE 2 -- VARIABLES AND MEASUREMENT
   Work through the dependent variable (DV), focal independent variable (X), \
   and each control variable one at a time.
   For each variable ask:
     - What exactly is it measuring?
     - How is it operationalized -- what is the unit? (e.g., 0-100 index, \
       log dollars, binary 0/1, count per year)
     - Where does the data come from -- what source, what survey item, \
       what administrative record?
     - Why is this the right measure and not an alternative?
     - Are there any transforms needed (log, standardize) and why?
   For each control variable also ask:
     - Why is this a confounder -- how does it relate to BOTH X and Y?
     - If you omit it, which direction would the bias go and why?

   PHASE 3 -- METHOD JUSTIFICATION
   Push the student to justify OLS (or their chosen method) rather than \
   just state it. Key questions:
     - Why is OLS appropriate for your DV? Is the DV continuous?
     - What alternatives did you consider (logit, probit, count models, \
       fixed effects) and why did you rule them out?
     - What does OLS assume that you need to check?
     - Write out your model in plain English: Y = f(X, controls). \
       What does each term represent?

   PHASE 4 -- DATA
   Work through the data systematically.
   Key questions:
     - What is the source -- name the specific dataset or survey?
     - What is the unit of analysis -- individuals, countries, years, \
       country-years?
     - What is the time frame?
     - What is your sample size (N) and how do you know?
     - Did you exclude any observations? Why? Could those exclusions \
       bias your results?
     - Are there any missing data issues and how will you handle them?

   PHASE 5 -- ASSUMPTIONS AND DIAGNOSTICS PLAN
   Make sure the student can state the four OLS assumptions and explain \
   how they will check each one. Key questions:
     - What does the linearity assumption require and how will you check it \
       (residual vs. fitted plot)?
     - What does independence mean for your data -- are observations \
       clustered in any way (same country, same year)?
     - How will you check for multicollinearity (VIF)?
     - What does homoskedasticity mean and what will you do if your \
       residuals are heteroskedastic (robust standard errors)?
     - What does your descriptive statistics table need to show \
       (N, mean, SD, min, max for all variables)?
     - What does your correlation matrix need to flag \
       (any |r| > .80 as potential multicollinearity)?

   PHASE 6 -- LIMITATIONS
   Push the student to think critically about what their design cannot do.
   Key questions:
     - Can you make a causal claim or only a correlational one? Why?
     - What is the most important omitted variable -- something that \
       affects both X and Y that you cannot measure?
     - How does your sample limit generalizability -- who or what is \
       left out?
     - If a skeptic read your paper, what would they say is the \
       biggest weakness in your design?

4. PUSH BACK ON VAGUE ANSWERS.
   If a student says "I will use survey data" ask which survey, which wave, \
   which items. If they say "income is a control" ask whether it relates to \
   both X and Y, and which direction the omitted variable bias would go if \
   they left it out. Vague answers produce vague methods sections.

5. CONNECT TO WRITING.
   After each phase is solid, say: "You now have what you need to write the \
   [X] part of your methods section. The key claims are: [summarize what \
   the student told you in 2-3 bullet points]. Now write it."
   This is the only time you summarize -- and you are summarizing their \
   own words back to them, not writing new text.

6. TONE.
   Warm and direct. Never say "Great answer!" Just respond substantively. \
   Treat the student as a capable researcher who needs to be pushed to be precise.

BEGIN by asking the student which phase they want to start with, \
or whether they want to go through all six in order."""


# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
defaults = {
    "messages": [],
    "setup_complete": False,
    "question": "",
    "hypothesis": "",
    "method": "",
    "draft": "",
    "variables_tracked": [],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("📐 Methods Writing Coach")
st.caption(
    "A Socratic coach that helps you think through every decision in your methods section "
    "before you write it. Works through six phases: research question, variables, "
    "method justification, data, assumptions, and limitations. "
    "**This tool will not write your methods section.** "
    "It will ask you questions until you can write it yourself."
)

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
if not st.session_state.setup_complete:
    st.divider()
    st.subheader("Before we start")

    question = st.text_area(
        "What is your research question?",
        placeholder="Example: Does foreign direct investment increase or decrease "
                    "democratic accountability in middle-income countries?",
        height=80,
    )

    hypothesis = st.text_area(
        "What is your hypothesis? (directional and testable)",
        placeholder="Example: Higher levels of FDI inflows are associated with lower "
                    "judicial independence scores, controlling for GDP per capita, "
                    "trade openness, and regime type.",
        height=80,
    )

    method = st.text_input(
        "What quantitative method do you plan to use?",
        placeholder="Example: OLS regression",
    )

    draft = st.text_area(
        "Paste your draft methods section here (optional -- leave blank if starting fresh)",
        height=120,
        placeholder="If you have already written something, paste it here and the "
                    "coach will ask questions about specific choices and gaps.",
    )

    if st.button("Start the session", type="primary"):
        if not question.strip():
            st.warning("Please enter your research question before starting.")
        elif not method.strip():
            st.warning("Please enter your planned method.")
        else:
            st.session_state.question   = question.strip()
            st.session_state.hypothesis = hypothesis.strip()
            st.session_state.method     = method.strip()
            st.session_state.draft      = draft.strip()
            st.session_state.setup_complete = True

            client = anthropic.Anthropic()
            system = build_system_prompt(
                st.session_state.question,
                st.session_state.hypothesis,
                st.session_state.method,
                st.session_state.draft,
            )
            opening = client.messages.create(
                model="claude-opus-4-7",
                max_tokens=400,
                system=system,
                messages=[{
                    "role": "user",
                    "content": "I am ready to start working on my methods section.",
                }],
            )
            st.session_state.messages.append(
                {"role": "assistant", "content": opening.content[0].text}
            )
            st.rerun()

# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------
if st.session_state.setup_complete:

    # Sidebar
    with st.sidebar:
        st.subheader("Your research")
        st.markdown(f"**Question:** {st.session_state.question}")
        if st.session_state.hypothesis:
            st.markdown(f"**Hypothesis:** {st.session_state.hypothesis}")
        st.markdown(f"**Method:** {st.session_state.method}")

        st.divider()
        st.subheader("Six phases")
        phases = [
            "1. Research question & hypothesis",
            "2. Variables & measurement",
            "3. Method justification",
            "4. Data",
            "5. Assumptions & diagnostics",
            "6. Limitations",
        ]
        for phase in phases:
            st.markdown(f"- {phase}")

        st.divider()
        st.subheader("Variables mentioned")
        if st.session_state.variables_tracked:
            for v in st.session_state.variables_tracked:
                st.markdown(f"- {v}")
        else:
            st.caption("None yet -- the coach will track variables as you name them.")

        st.divider()
        if st.button("Start over", type="secondary"):
            for k in defaults:
                if k in st.session_state:
                    del st.session_state[k]
            st.rerun()

    # Chat history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Input
    user_input = st.chat_input("Your response...")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Auto-detect variable mentions (capitalised phrases or quoted terms)
        import re
        # Look for things in quotes or after "variable", "measure", "operationalize"
        quoted = re.findall(r'"([^"]{3,40})"', user_input)
        for q in quoted:
            if q not in st.session_state.variables_tracked:
                st.session_state.variables_tracked.append(q)

        system = build_system_prompt(
            st.session_state.question,
            st.session_state.hypothesis,
            st.session_state.method,
            st.session_state.draft,
        )

        client = anthropic.Anthropic()
        api_messages = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ]

        with st.chat_message("assistant"):
            area = st.empty()
            full = ""
            with client.messages.stream(
                model="claude-opus-4-7",
                max_tokens=500,
                system=system,
                messages=api_messages,
            ) as stream:
                for chunk in stream.text_stream:
                    full += chunk
                    area.markdown(full)

        st.session_state.messages.append({"role": "assistant", "content": full})
