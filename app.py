
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader

# Load API Key
load_dotenv()
API_KEY = os.getenv("GROQ_API_KEY")

# Page Settings
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Analyzer")
st.write("Upload your resume and get AI-powered analysis.")

# Check API Key
if not API_KEY:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

# Initialize Groq
client = Groq(api_key=API_KEY)

# Resume Upload
resume_file = st.file_uploader(
    "Upload your Resume (PDF)",
    type=["pdf"]
)

# Extract PDF Text
def extract_resume_text(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text


# Resume Analysis Function
def analyze_resume(resume_text):

    prompt = f"""
    Analyze the following resume.

    Provide:
    1. Resume Summary
    2. Technical Skills
    3. Soft Skills
    4. Education Details
    5. Work Experience
    6. Strengths
    7. Missing Information
    8. Improvement Suggestions
    9. Five Interview Questions

    Do not invent information.

    Resume:
    {resume_text}
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_completion_tokens=2000
    )

    return response.choices[0].message.content


# Job Matching Function
def match_job_description(resume_text, job_description):

    prompt = f"""
    Compare the resume with the job description.

    RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}

    Provide:
    1. Overall Match Percentage (AI estimate)
    2. Matching Skills
    3. Missing Skills
    4. Relevant Experience
    5. Improvement Suggestions
    6. Final Recommendation

    Do not invent information.
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_completion_tokens=1500
    )

    return response.choices[0].message.content


# Main Resume Analysis
if resume_file is not None:

    resume_text = extract_resume_text(resume_file)

    if not resume_text.strip():
        st.error("No readable text found in this PDF.")

    else:
        st.success("Resume uploaded successfully!")

        if st.button("Analyze My Resume"):

            try:
                with st.spinner("AI is analyzing your resume..."):
                    result = analyze_resume(resume_text)

                st.success("Analysis Completed!")
                st.subheader("Resume Analysis")
                st.markdown(result)

                st.download_button(
                    "Download Analysis",
                    result,
                    file_name="resume_analysis.txt",
                    mime="text/plain"
                )

            except Exception as e:
                st.error(f"Error: {e}")


# Job Description Matching
st.divider()
st.subheader("💼 Job Description Matching")

job_description = st.text_area(
    "Paste Job Description Here",
    height=200,
    placeholder="Paste job requirements here..."
)

if st.button("Match My Resume With Job"):

    if resume_file is None:
        st.warning("Please upload your resume first.")

    elif not job_description.strip():
        st.warning("Please enter a job description.")

    else:
        try:
            resume_text = extract_resume_text(resume_file)

            with st.spinner("Matching your resume with the job..."):
                result = match_job_description(
                    resume_text,
                    job_description
                )

            st.success("Job Matching Completed!")
            st.subheader("Job Match Result")
            st.markdown(result)

            st.download_button(
                "Download Job Match Result",
                result,
                file_name="job_match_result.txt",
                mime="text/plain"
            )

        except Exception as e:
            st.error(f"Error: {e}")


# Footer
st.divider()
st.caption("Powered by Python, Streamlit and Groq AI.")
