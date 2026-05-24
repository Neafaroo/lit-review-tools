import zipfile
import xml.etree.ElementTree as ET
import streamlit as st
import anthropic

WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def extract_text(uploaded_file) -> str:
    with zipfile.ZipFile(uploaded_file, "r") as z:
        with z.open("word/document.xml") as f:
            tree = ET.parse(f)
    root = tree.getroot()
    paragraphs = []
    for p in root.iter(f"{{{WORD_NS}}}p"):
        texts = [t.text for t in p.iter(f"{{{WORD_NS}}}t") if t.text]
        text = "".join(texts).strip()
        if text:
            paragraphs.append(text)
    return "\n\n".join(paragraphs)


def build_prompt(text: str, argument: str, field: str) -> str:
    field_str = field.strip() if field.strip() else "an unspecified academic field"
    argument_block = (
        f'\nThe student has stated their core argument as:\n"{argument.strip()}"\n'
        if argument.strip()
        else "\nNo core argument was provided — infer it from the text if possible, then assess whether it is visible to readers.\n"
    )
    return f"""You are an expert dissertation advisor reviewing a graduate student's literature review in {field_str}.
{argument_block}
Below is the full text of the literature review. Analyze it rigorously across all eight dimensions listed. For each dimension:
- Give a **rating**: Strong / Adequate / Needs Work / Missing
- Write 2–4 sentences of specific, evidence-based feedback
- Quote directly from the text when criticizing or praising a specific passage
- Provide at least one concrete, actionable suggestion for improvement

The eight dimensions are:

1. **Argument vs. Summary** — Does the review build an argument, or merely catalog sources? Each paragraph should advance a claim, not just describe what someone else said.

2. **Synthesis** — Are sources grouped thematically and compared with each other, or treated one-by-one? A strong review shows relationships between sources (agreement, tension, building on each other).

3. **Gap Identification** — Does the review explicitly identify what is missing, contested, or unresolved in existing literature? The student's research should be positioned as filling a gap.

4. **Core Claim Visibility** — By the end of the review, is the dissertation's central argument clearly set up? The reader should understand WHY this research is needed and what it will contribute.

5. **Counterargument Engagement** — Does the review acknowledge and address perspectives that challenge the dissertation's argument? Ignoring opposition weakens credibility.

6. **Citation Integrity** — Are all sources cited in-text also present in the reference list? Flag any in-text citations that appear to be missing from the bibliography.

7. **Section Transitions** — Do sections connect logically? Each section should explain how it relates to what came before and what it sets up for next.

8. **Theoretical Coherence** — Do the theoretical frameworks fit together? If multiple theories are introduced, explain how they relate and why the combination is appropriate for this research.

After the eight dimensions, write a short **Summary** (3–5 sentences) identifying the two or three most important changes the student should make before the next revision.

---

LITERATURE REVIEW TEXT:

{text}
"""


# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Literature Review Analyzer",
    page_icon="📚",
    layout="centered",
)

st.title("📚 Literature Review Analyzer")
st.caption(
    "Upload your literature review (.docx), describe your dissertation argument, "
    "and receive structured feedback across eight dimensions of scholarly writing."
)

# ── Inputs ───────────────────────────────────────────────────────────────────
uploaded = st.file_uploader("Upload your literature review (.docx)", type=["docx"])

argument = st.text_area(
    "Your dissertation's core argument (recommended)",
    placeholder="Example: Local institutions are not stagnant — they adapt dynamically in response to resource crises.",
    height=80,
)

field = st.text_input(
    "Academic field or discipline (optional)",
    placeholder="Example: political science, public health, sociology",
)

# ── Run ───────────────────────────────────────────────────────────────────────
if st.button("Analyze my literature review", type="primary", disabled=uploaded is None):
    with st.spinner("Extracting text from your document..."):
        try:
            text = extract_text(uploaded)
        except Exception as e:
            st.error(f"Could not read the file: {e}")
            st.stop()

    word_count = len(text.split())
    st.info(f"Extracted {word_count:,} words. Sending to Claude for analysis — this may take 30–60 seconds.")

    prompt = build_prompt(text, argument, field)
    client = anthropic.Anthropic()

    st.divider()
    st.subheader("Analysis")
    output_area = st.empty()
    full_response = ""

    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        for chunk in stream.text_stream:
            full_response += chunk
            output_area.markdown(full_response)

    st.divider()
    st.download_button(
        label="Download feedback as text",
        data=full_response,
        file_name="lit_review_feedback.txt",
        mime="text/plain",
    )
