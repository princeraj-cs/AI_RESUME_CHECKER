import streamlit as st 
import PyPDF2
import io
import os
import time
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="AI Resume Analysis", page_icon="📃", layout="centered")

st.title("📄 AI Resume Checker")
st.markdown("Upload your resume and get AI-powered feedback and analysis!")

OPEN_API_KEY = os.getenv("OPEN_AI_KEY")

uploaded_file = st.file_uploader("Upload your resume(PDF or TXT)", type=["pdf", "txt"])
job_role = st.text_input("Enter the job role you are targeting (optional)")

analyze = st.button("Analyze button")

def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n"
    return text

def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    return uploaded_file.read().decode("utf-8")


if analyze and uploaded_file:
    try: 
        st.markdown("Analyzing...")
        file_content = extract_text_from_file(uploaded_file)
        
        if not file_content.strip():
            st.error("File does not have any content...")
            st.stop()

        prompt = f"""

        Analyze the given resume critically and professionally. Do not give generic praise. Give honest and constructive feedback like a recruiter reviewing a resume for a job or internship.

        Evaluate the resume on:
        
        1. Overall Resume Score (out of 100)
        2. ATS Compatibility Score (out of 100)
        3. Strengths
        4. Weaknesses
        5. Missing Skills or Sections
        6. Resume Formatting Issues
        7. Grammar or Writing Mistakes
        8. Project Quality
        9. Suggestions for Improvement
        10. Final Verdict

        Be strict and explain what needs improvement and why.

        If no role is mentioned, assume the resume is for general job role

        Return the response in this format:

        Overall Score:  
        ATS Score:  
        Strengths:  
        Weaknesses:  
        Missing Sections:  
        Formatting Issues:  
        Project Review:  
        Grammar Issues:  
        Suggestions:  
        Final Verdict:  

        Resume:
        {file_content}
        """
    
        client = OpenAI(api_key=OPEN_API_KEY)
        response = client.chat.completions.create(
            model = "gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert resume reviewer and ATS analyzer with many years of experience."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=1,
            max_completion_tokens=1000
        )
        st.markdown("### AI Analysis Result")
        analysis_data = response.choices[0].message.content

        def stream_data():
            chunk_size = 6
            delay = 0.01
            for i in range(0, len(analysis_data), chunk_size):
                yield analysis_data[i:i+chunk_size]
                time.sleep(delay)

        st.write_stream(stream_data())

    
    except Exception as e:
        st.error(f"An error occured: {str(e)}")
        