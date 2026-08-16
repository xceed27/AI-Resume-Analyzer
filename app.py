import streamlit as st
from pypdf import PdfReader
import re
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    st.error("Gemini API key not found. Please check your .env file.")
    st.stop()

client = genai.Client(api_key=GEMINI_API_KEY)
SKILLS = [
    "python",
    "sql",
    "excel",
    "power bi",
    "tableau",
    "machine learning",
    "deep learning",
    "pandas",
    "numpy",
    "scikit-learn",
    "tensorflow",
    "pytorch",
    "nlp",
    "statistics",
    "data visualization",
    "powerpoint",
    "git",
    "github",
    "aws",
    "azure",
    "docker",
]
def find_skills(text):
    text = text.lower()

    found_skills = []

    for skill in SKILLS:
        pattern = r"\b" + re.escape(skill) + r"\b"

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills
def calculate_ats_score(resume_text, matching_skills, job_skills):

    # 1. Skill match score - 70%
    if job_skills:
        skill_score = (len(matching_skills) / len(job_skills)) * 70
    else:
        skill_score = 0

    # 2. Resume completeness - 30%
    resume_lower = resume_text.lower()

    important_sections = [
        "education",
        "experience",
        "skills",
        "projects",
        "email"
    ]

    sections_found = 0

    for section in important_sections:
        if section in resume_lower:
            sections_found += 1

    completeness_score = (sections_found / len(important_sections)) * 30

    # Final ATS-style score
    ats_score = skill_score + completeness_score

    return round(ats_score)


   
def analyze_with_gemini(resume_text, job_description):

    prompt = f"""
You are an expert resume and career analyst.

Analyze the following resume against the job description.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}

Provide the analysis in the following sections:

1. Overall Assessment
2. Candidate Strengths
3. Missing Skills
4. Resume Improvement Suggestions
5. Job Fit Explanation

Keep the response practical and specific to the candidate.
"""

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=prompt
    )

    return response.text

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Analyzer")

st.markdown(
    "### Analyze your resume against any job description using AI."
)

st.write(
    "Get an ATS-style score, identify missing skills, "
    "and receive personalized resume improvement suggestions."
)

st.divider()

st.subheader("1️⃣ Upload Your Resume")

resume_file = st.file_uploader(
    "Choose your resume PDF",
    type=["pdf"],
    help="Upload a text-based PDF resume."
)

st.subheader("2️⃣ Paste the Job Description")

job_description = st.text_area(
    "Job Description",
    height=250,
    placeholder="Paste the job description here..."
)

if resume_file is not None:
    st.success("Resume uploaded successfully!")

    reader = PdfReader(resume_file)

    resume_text = ""

    for page in reader.pages:
        text = page.extract_text()

        if text:
            resume_text += text

    st.subheader("Extracted Resume Text")

    st.text_area(
        "Resume Content",
        resume_text,
        height=400
    )
    if not resume_text.strip():
        st.warning(
            "Could not extract text from this PDF. "
            "Please upload a text-based PDF resume."
        )
        st.stop()
    if resume_file is not None and job_description.strip():

        resume_skills = find_skills(resume_text)
        job_skills = find_skills(job_description)

        matching_skills = [
            skill for skill in job_skills
            if skill in resume_skills
        ]

        missing_skills = [
            skill for skill in job_skills
            if skill not in resume_skills
        ]

        ats_score = calculate_ats_score(
            resume_text,
            matching_skills,
            job_skills
        )
        st.divider()

        st.subheader("📊 Resume Analysis")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "ATS Score",
                f"{ats_score:.0f}%"
            )

        with col2:
            st.metric(
                "Matching Skills",
                len(matching_skills)
            )

        with col3:
            st.metric(
                "Missing Skills",
                len(missing_skills)
            )

        st.subheader("✅ Matching Skills")

        if matching_skills:
            for skill in matching_skills:
                st.write(f"✓ {skill.title()}")
        else:
            st.write("No matching skills found.")

        st.subheader("❌ Missing Skills")

        if missing_skills:
            for skill in missing_skills:
                st.write(f"✗ {skill.title()}")
        else:
            st.write("No missing skills!")


        st.divider()

        st.subheader("🤖 AI Resume Analysis")

        if st.button("Analyze Resume with Gemini"):

            with st.spinner("Gemini is analyzing your resume..."):
                try:
                    ai_analysis = analyze_with_gemini(
                        resume_text,
                        job_description
                    )

                    st.markdown(ai_analysis)

                except Exception as e:
                    st.error(
                        "Gemini analysis failed. "
                        "Please check your API key, internet connection, "
                        "or API usage limits."
                    )