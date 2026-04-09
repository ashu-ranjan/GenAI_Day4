"""
Healthcare Blog Generator — CrewAI Multi-Agent System
======================================================
Architecture  : 3-agent sequential pipeline (Researcher → Writer → Editor)
Stack         : CrewAI · OpenAI · Streamlit
Safety policy : Informational tone only; no definitive medical advice.
"""

import os
import time
import streamlit as st
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from pydantic import BaseModel

# ── Environment ──────────────────────────────────────────────────────────────
load_dotenv()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HealthBlog AI",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main { background: #f8fafc; }

    /* Hero banner */
    .hero {
        background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 100%);
        border-radius: 16px;
        padding: 2.5rem 2rem;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(99,102,241,0.18);
    }
    .hero h1 { font-size: 2.2rem; font-weight: 700; margin: 0 0 0.4rem 0; }
    .hero p  { font-size: 1.05rem; opacity: 0.92; margin: 0; }

    /* Cards */
    .agent-card {
        background: white;
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        border-left: 4px solid;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        margin-bottom: 0.8rem;
    }
    .card-researcher { border-color: #0ea5e9; }
    .card-writer     { border-color: #10b981; }
    .card-editor     { border-color: #f59e0b; }

    .agent-card h4 { margin: 0 0 0.3rem 0; font-size: 0.95rem; font-weight: 600; }
    .agent-card p  { margin: 0; font-size: 0.82rem; color: #64748b; }

    /* Output area */
    .output-box {
        background: white;
        border-radius: 14px;
        padding: 2rem;
        box-shadow: 0 2px 16px rgba(0,0,0,0.07);
        border: 1px solid #e2e8f0;
    }

    /* Status pill */
    .status-pill {
        display: inline-block;
        padding: 0.25rem 0.9rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .pill-running  { background: #dbeafe; color: #1d4ed8; }
    .pill-done     { background: #dcfce7; color: #166534; }
    .pill-error    { background: #fee2e2; color: #991b1b; }

    /* Sidebar */
    section[data-testid="stSidebar"] { background: #f1f5f9; }

    /* Disclaimer */
    .disclaimer {
        background: #fffbeb;
        border: 1px solid #fcd34d;
        border-radius: 10px;
        padding: 0.9rem 1.2rem;
        font-size: 0.82rem;
        color: #92400e;
        margin-top: 1.5rem;
    }

    /* Generate button */
    div[data-testid="stButton"] > button {
        background: linear-gradient(135deg, #0ea5e9, #6366f1);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 2rem;
        font-weight: 600;
        font-size: 1rem;
        width: 100%;
        transition: opacity 0.2s;
    }
    div[data-testid="stButton"] > button:hover { opacity: 0.88; }

    /* Progress step */
    .step {
        display: flex;
        align-items: center;
        gap: 0.7rem;
        padding: 0.55rem 0;
        font-size: 0.88rem;
        color: #374151;
    }
    .step-icon { font-size: 1.1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ── Pydantic output schemas ───────────────────────────────────────────────────
class ResearchOutput(BaseModel):
    topic: str
    key_facts: list[str]
    outline: list[str]
    safety_note: str


class DraftOutput(BaseModel):
    title: str
    sections: list[dict]   # [{"heading": ..., "body": ...}]
    word_count_estimate: int


# ── Agent & Task factory ──────────────────────────────────────────────────────
def build_crew(topic: str, model: str, temperature: float) -> Crew:
    """Construct the 3-agent crew for the given healthcare topic."""

    llm_cfg = LLM(model=model, temperature=temperature)

    # ── Agent 1 · Researcher ─────────────────────────────────────────────────
    researcher = Agent(
        role="Healthcare Research Specialist",
        goal=(
            "Gather accurate, evidence-based healthcare information about the "
            "given topic, identify key facts, and produce a clear structured "
            "outline suitable for a patient-education blog post."
        ),
        backstory=(
            "You are a meticulous healthcare researcher with expertise in "
            "translating peer-reviewed medical knowledge into plain-language "
            "summaries. You always flag uncertainty and never make definitive "
            "clinical claims. Your outlines are logical, safe, and reader-focused."
        ),
        verbose=False,
        allow_delegation=False,
        llm=llm_cfg,
    )

    # ── Agent 2 · Writer ─────────────────────────────────────────────────────
    writer = Agent(
        role="Patient-Education Content Writer",
        goal=(
            "Transform the research outline into an engaging, easy-to-read "
            "blog post written at a 7th-grade reading level, using warm, "
            "empathetic language suitable for patients and caregivers."
        ),
        backstory=(
            "You are a skilled health communicator who excels at turning "
            "complex medical concepts into clear, supportive narratives. "
            "You structure content with informative headings, short paragraphs, "
            "and actionable tips — always reminding readers to consult their doctor."
        ),
        verbose=False,
        allow_delegation=False,
        llm=llm_cfg,
    )

    # ── Agent 3 · Editor ─────────────────────────────────────────────────────
    editor = Agent(
        role="Medical Content Editor",
        goal=(
            "Review and refine the blog draft for medical accuracy, readability, "
            "tone consistency, and safety. Remove jargon, soften overconfident "
            "claims, and ensure the final article is polished and publication-ready."
        ),
        backstory=(
            "You are a senior health-content editor with a background in both "
            "clinical communication and editorial standards. You catch ambiguous "
            "phrasing, replace jargon with plain language, and ensure every "
            "statement is appropriately qualified. Your edits protect readers "
            "without sacrificing engagement."
        ),
        verbose=False,
        allow_delegation=False,
        llm=llm_cfg,
    )

    # ── Task 1 · Research ────────────────────────────────────────────────────
    research_task = Task(
        description=f"""
Research the healthcare topic: **{topic}**

Your deliverable must include:
1. A brief overview (2-3 sentences) of what the topic is.
2. 5-8 key facts sourced from general medical knowledge (no citations needed,
   but must be well-established and non-controversial).
3. A structured blog outline with 4-6 section headings and one-sentence
   descriptions of what each section will cover.
4. A short safety note reminding readers this is general information only.

Format your output as clearly labelled sections:
OVERVIEW / KEY FACTS / OUTLINE / SAFETY NOTE

Topic: {topic}
""",
        expected_output=(
            "A structured research document with OVERVIEW, KEY FACTS (bullet list), "
            "OUTLINE (numbered sections with descriptions), and a SAFETY NOTE. "
            "Must be factual, safe, and written in plain language."
        ),
        agent=researcher,
    )

    # ── Task 2 · Write ───────────────────────────────────────────────────────
    write_task = Task(
        description=f"""
Using the research outline provided, write a complete patient-education blog post
about: **{topic}**

Guidelines:
- Title: Engaging, clear, and keyword-friendly (no clickbait).
- Length: 600–900 words.
- Reading level: 7th grade (short sentences, active voice, no jargon).
- Structure: Follow the outline sections; use H2 headings for each.
- Tone: Warm, empathetic, empowering — like a knowledgeable friend.
- Include: A brief intro, body sections from the outline, and a conclusion
  with 3-5 actionable takeaways.
- Always include a disclaimer paragraph at the end: "This article is for
  informational purposes only. Please consult a qualified healthcare
  professional before making any health decisions."
- Do NOT make definitive diagnostic or prescriptive claims.
""",
        expected_output=(
            "A complete Markdown blog post (600-900 words) with a compelling title, "
            "structured H2 sections, engaging body content, actionable takeaways, "
            "and a medical disclaimer at the end."
        ),
        agent=writer,
        context=[research_task],
    )

    # ── Task 3 · Edit ────────────────────────────────────────────────────────
    edit_task = Task(
        description=f"""
Edit and polish the blog post draft about: **{topic}**

Editorial checklist:
1. **Clarity**: Replace any medical jargon with plain-language equivalents.
2. **Safety**: Soften any overconfident claims (e.g., "X cures Y" → "X may help
   support Y"). Ensure the disclaimer is present and clear.
3. **Readability**: Vary sentence length, improve flow, fix grammar/spelling.
4. **Tone**: Maintain warm, empathetic, non-alarmist voice throughout.
5. **Structure**: Ensure headings are logical, intro is compelling, conclusion
   is actionable.
6. **Length**: Keep within 650–950 words in the final version.
7. **Format**: Return clean Markdown only — no editorial comments, no meta-notes.

Return ONLY the final, publication-ready Markdown blog post.
""",
        expected_output=(
            "A polished, publication-ready Markdown blog post. Clean Markdown only — "
            "no editorial annotations. Medically safe, readable, engaging, and "
            "ending with a clear informational disclaimer."
        ),
        agent=editor,
        context=[write_task],
    )

    # ── Crew ─────────────────────────────────────────────────────────────────
    crew = Crew(
        agents=[researcher, writer, editor],
        tasks=[research_task, write_task, edit_task],
        process=Process.sequential,
        verbose=False,
    )
    return crew


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Your key is never stored — used only for this session.",
    )

    model_choice = st.selectbox(
        "Model",
        ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
        index=0,
        help="gpt-4o gives best quality; gpt-4o-mini is faster and cheaper.",
    )

    temperature = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=0.4,
        step=0.05,
        help="Lower = more factual; Higher = more creative.",
    )

    st.markdown("---")
    st.markdown("### 🤖 Agent Pipeline")

    st.markdown(
        """
        <div class="agent-card card-researcher">
            <h4>🔬 Researcher</h4>
            <p>Gathers key facts & builds a structured outline</p>
        </div>
        <div class="agent-card card-writer">
            <h4>✍️ Writer</h4>
            <p>Turns the outline into an engaging draft</p>
        </div>
        <div class="agent-card card-editor">
            <h4>📝 Editor</h4>
            <p>Polishes tone, safety & readability</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown(
        "<div style='font-size:0.78rem;color:#94a3b8;'>"
        "Built with CrewAI · OpenAI · Streamlit</div>",
        unsafe_allow_html=True,
    )

# ── Main layout ───────────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="hero">
        <h1>🏥 HealthBlog AI</h1>
        <p>Generate patient-friendly healthcare blog posts with a 3-agent AI pipeline</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_input, col_output = st.columns([1, 1.6], gap="large")

with col_input:
    st.markdown("#### 📋 Blog Topic")

    example_topics = [
        "How to manage diabetes naturally",
        "Understanding high blood pressure",
        "Tips for better sleep hygiene",
        "Managing anxiety without medication",
        "Heart-healthy diet for beginners",
        "Early signs of thyroid problems",
        "How to boost your immune system",
    ]

    selected_example = st.selectbox(
        "Quick-select an example topic:",
        ["— choose or type your own below —"] + example_topics,
    )

    topic_input = st.text_area(
        "Or enter a custom healthcare topic:",
        value="" if selected_example.startswith("—") else selected_example,
        height=90,
        placeholder="e.g., Managing chronic back pain with lifestyle changes",
    )

    st.markdown(
        """
        <div class="disclaimer">
            ⚠️ <strong>Disclaimer:</strong> Generated content is for informational
            purposes only and does not constitute medical advice. Always consult a
            qualified healthcare professional for personal health decisions.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)
    generate_btn = st.button("🚀 Generate Blog Post", use_container_width=True)

with col_output:
    st.markdown("#### 📄 Generated Article")
    output_placeholder = st.empty()
    output_placeholder.markdown(
        "<div class='output-box' style='color:#94a3b8;min-height:300px;"
        "display:flex;align-items:center;justify-content:center;'>"
        "<span>Your article will appear here…</span></div>",
        unsafe_allow_html=True,
    )

# ── Generation logic ──────────────────────────────────────────────────────────
if generate_btn:
    topic = topic_input.strip()

    # Validation
    if not api_key:
        st.error("Please enter your OpenAI API key in the sidebar.")
        st.stop()
    if not topic:
        st.error("Please enter a healthcare topic.")
        st.stop()
    if len(topic) < 5:
        st.error("Topic is too short. Please be more descriptive.")
        st.stop()

    os.environ["OPENAI_API_KEY"] = api_key

    with col_output:
        with st.spinner(""):
            # Live progress
            progress_area = st.empty()

            def show_step(icon: str, label: str, done: bool = False):
                check = "✅" if done else "⏳"
                progress_area.markdown(
                    f"""
                    <div class="output-box" style="min-height:180px;">
                        <div style="font-weight:600;margin-bottom:1rem;color:#1e293b;">
                            {icon} {label}
                        </div>
                        <div class="step"><span class="step-icon">🔬</span>
                            Researcher — gathering facts & building outline
                            {"✅" if done else ""}
                        </div>
                        <div class="step" style="opacity:{'1' if done else '0.4'};">
                            <span class="step-icon">✍️</span>
                            Writer — drafting the blog post
                            {"✅" if done else ""}
                        </div>
                        <div class="step" style="opacity:{'1' if done else '0.2'};">
                            <span class="step-icon">📝</span>
                            Editor — polishing for safety & readability
                            {"✅" if done else ""}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            show_step("⚙️", "Running AI pipeline…")

            try:
                crew = build_crew(topic, model_choice, temperature)
                result = crew.kickoff(inputs={"topic": topic})

                # Extract raw string from CrewAI result
                if hasattr(result, "raw"):
                    final_article = result.raw
                elif hasattr(result, "final_output"):
                    final_article = result.final_output
                else:
                    final_article = str(result)

                progress_area.empty()
                output_placeholder.empty()

                st.markdown(
                    "<span class='status-pill pill-done'>✅ Complete</span>",
                    unsafe_allow_html=True,
                )

                with st.container():
                    st.markdown(
                        "<div class='output-box'>", unsafe_allow_html=True
                    )
                    st.markdown(final_article)
                    st.markdown("</div>", unsafe_allow_html=True)

                # Download button
                st.download_button(
                    label="⬇️ Download as Markdown",
                    data=final_article,
                    file_name=f"healthblog_{topic[:40].replace(' ','_')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )

            except Exception as exc:
                progress_area.empty()
                st.markdown(
                    "<span class='status-pill pill-error'>❌ Error</span>",
                    unsafe_allow_html=True,
                )
                st.error(f"Generation failed: {exc}")
                st.info(
                    "Check your API key, model access, and internet connection. "
                    "If using gpt-4o, ensure your account has access to that model."
                )
