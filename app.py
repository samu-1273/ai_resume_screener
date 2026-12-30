import streamlit as st
from utils.llm_helper import screen_resume
from utils.pdf_parser import extract_text_from_pdf

st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="📄",
    layout="centered",
)

st.title("AI Resume Screener")
st.caption("Upload a resume PDF and paste a job description for an instant match review.")

with st.sidebar:
    st.header("Settings")
    model_name = st.selectbox(
        "Model",
        options=["gemini-2.5-flash", "gemini-2.5-flash-lite"],
        index=0,
    )
    api_key_input = st.text_input(
        "Gemini API Key (optional if set in Secrets/.env)",
        type="password",
        placeholder="AIza...",
    )

uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
job_description = st.text_area(
    "Job Description",
    height=180,
    placeholder="Paste the role requirements, skills, and qualifications here...",
)

analyze_clicked = st.button("Screen Resume", type="primary", use_container_width=True)

if analyze_clicked:
    if not uploaded_file:
        st.warning("Please upload a PDF resume first.")
        st.stop()
    if not job_description.strip():
        st.warning("Please paste a job description.")
        st.stop()

    with st.spinner("Extracting resume text and analyzing fit..."):
        try:
            resume_text = extract_text_from_pdf(uploaded_file)
            if not resume_text:
                st.error("Could not extract text from this PDF. Try a text-based PDF.")
                st.stop()

            result = screen_resume(
                resume_text=resume_text,
                job_description=job_description,
                model_name=model_name,
                api_key=api_key_input,
            )
        except Exception as exc:
            st.error(f"Screening failed: {exc}")
            st.stop()

    st.divider()
    col1, col2 = st.columns([1, 3])
    with col1:
        st.metric("Match Score", f"{result.match_score}/100")
    with col2:
        st.write("**Summary**")
        st.write(result.summary)

    left, right = st.columns(2)
    with left:
        st.subheader("Strengths")
        for item in result.strengths:
            st.write(f"- {item}")

    with right:
        st.subheader("Missing Keywords")
        if result.missing_keywords:
            for item in result.missing_keywords:
                st.write(f"- {item}")
        else:
            st.write("No major gaps detected.")

    st.subheader("Actionable Suggestions")
    for idx, tip in enumerate(result.suggestions, start=1):
        st.write(f"{idx}. {tip}")