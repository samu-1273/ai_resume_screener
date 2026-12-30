import os
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()


class ScreeningResult(BaseModel):
    match_score: int = Field(
        description="Overall ATS match score from 0 to 100 based on job alignment."
    )
    summary: str = Field(
        description="Concise 2-3 sentence summary of candidate fit."
    )
    strengths: List[str] = Field(
        description="Top 3-5 matching skills or experiences from the resume."
    )
    missing_keywords: List[str] = Field(
        description="Important skills, tools, or keywords from the job description missing in the resume."
    )
    suggestions: List[str] = Field(
        description="3-5 actionable improvements to strengthen the resume for this role."
    )


def get_api_key(override_key: str | None = None) -> str:
    """Resolve API key from UI input, Streamlit secrets, or environment variable."""
    if override_key and override_key.strip():
        return override_key.strip()

    try:
        import streamlit as st
        if "GEMINI_API_KEY" in st.secrets and st.secrets["GEMINI_API_KEY"]:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass

    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    raise ValueError(
        "GEMINI_API_KEY not found. Add it to .env locally, Streamlit Secrets on deploy, or the sidebar input."
    )


def screen_resume(
    resume_text: str,
    job_description: str,
    model_name: str = "gemini-2.5-flash",
    api_key: str | None = None,
) -> ScreeningResult:
    """Evaluate a resume against a job description using Gemini structured output."""
    resolved_key = get_api_key(api_key)
    client = genai.Client(api_key=resolved_key)

    prompt = f"""
You are a concise, objective technical recruiter and ATS evaluator.
Compare the candidate's resume against the target job description.
Base the match_score strictly on skills, projects, experience, and qualifications present in the resume.

JOB DESCRIPTION:
{job_description.strip()}

RESUME:
{resume_text[:30000].strip()}
""".strip()

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=ScreeningResult,
            temperature=0.2,
        ),
    )

    if response.parsed is not None:
        return response.parsed

    return ScreeningResult.model_validate_json(response.text)