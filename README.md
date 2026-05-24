# Graduate Research Writing Tools

Three Socratic coaching tools for graduate students. Each tool asks questions;
the student does the thinking. None of them will write for you.

---

## Tool 1: Literature Review Tutor (`tutor_app.py`)

A Socratic coach that helps you build a stronger literature review **while you
are reading**. It interrogates each source, pushes you to find connections across
sources, and helps you articulate the gap your dissertation fills.

**Three phases:**
1. Source interrogation -- main argument, evidence, limits, connection to your thesis
2. Building connections -- tensions and patterns across sources
3. Finding the gap -- the question no existing source answers

**How to use it:**
1. Open the Tutor app
2. Enter your dissertation topic and core argument
3. Tell it what source you just finished reading -- answer its questions
4. Repeat as you read more sources; it tracks what you have discussed

---

## Tool 2: Literature Review Analyzer (`app.py`)

Upload a finished or draft `.docx` literature review and get structured feedback
across eight dimensions of scholarly writing.

**Eight dimensions:**
1. Argument vs. Summary
2. Synthesis
3. Gap Identification
4. Core Claim Visibility
5. Counterargument Engagement
6. Citation Integrity
7. Section Transitions
8. Theoretical Coherence

**How to use it:**
1. Open the Analyzer app
2. Upload your `.docx` file
3. Enter your core argument and field
4. Click Analyze -- download the feedback report when done

---

## Tool 3: Methods Writing Coach (`methods_coach_app.py`)

A Socratic coach that helps you think through every decision in your methods
section **before you write it**. Works through six phases in order. It will
not write your methods section -- it will ask you questions until you can write
it yourself.

**Six phases:**
1. Research question and hypothesis -- specificity, falsifiability
2. Variables and measurement -- DV, focal X, each control (operationalization,
   units, source, confounder logic, omitted variable bias direction)
3. Method justification -- why OLS (or your method) and not the alternatives
4. Data -- specific dataset, unit of analysis, N, exclusions, missing data
5. Assumptions and diagnostics -- four OLS assumptions, residual plots, VIF,
   robust standard errors, Table 1 and correlation matrix requirements
6. Limitations -- causal vs. correlational claims, omitted variables,
   generalizability

**How to use it:**
1. Open the Methods Coach app
2. Enter your research question, hypothesis, planned method, and (optionally)
   paste a draft methods section
3. Answer its questions -- one at a time, for every decision
4. At the end of each phase, it summarizes your answers and says "Now write it"

**Recommended order:** Use the Tutor while reading, the Analyzer after your first
full draft, and the Methods Coach when you are ready to write your methods section.

---

## Deploying (for instructors)

All three tools live in this repository. Deploy each as a separate Streamlit app.

1. Fork this repository on GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in
3. **Deploy the Tutor:** New app -> this repo -> main file: `tutor_app.py`
4. **Deploy the Analyzer:** New app -> this repo -> main file: `app.py`
5. **Deploy the Methods Coach:** New app -> this repo -> main file: `methods_coach_app.py`
6. In each app's Settings -> **Secrets**, add:
   ```
   ANTHROPIC_API_KEY = "sk-ant-your-key-here"
   ```
7. Share the three URLs with students

**Suggested sequence for a methods course:**
- Week 2: Tutor (while reading for the literature review)
- Week 8: Analyzer (after the first full literature review draft)
- Week 10+: Methods Coach (when drafting the methods section)
