import streamlit as st
import os
from dotenv import load_dotenv
import requests
import docx
import fitz  # PyMuPDF

# Load API key
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Helper: Extract text from .docx
def extract_text_from_docx(file):
    doc = docx.Document(file)
    return '\n'.join([para.text for para in doc.paragraphs])

# Helper: Extract text from .pdf
def extract_text_from_pdf(file):
    text = ""
    try:
        with fitz.open(stream=file.read(), filetype="pdf") as pdf:
            for page in pdf:
                text += page.get_text()
    except Exception as e:
        text = ""
    return text

# Set page config
st.set_page_config(page_title="Resume Analyzer AI", layout="centered")

# UI
st.title("🧠 Resume Analyzer using Groq AI")
st.write("Upload your resume (PDF or DOCX) and get improvement suggestions based on AI.")

uploaded_file = st.file_uploader("📄 Upload Resume", type=["pdf", "docx"])

if uploaded_file is not None:
    # Extract resume text
    file_type = uploaded_file.name.split(".")[-1].lower()
    resume_text = ""
    if file_type == "pdf":
        resume_text = extract_text_from_pdf(uploaded_file)
    elif file_type == "docx":
        resume_text = extract_text_from_docx(uploaded_file)
    
    st.text(f"✅ Extracted Length: {len(resume_text)} characters")

    if not resume_text.strip():
        st.error("❌ Could not extract text from the file. Try uploading a different one.")
        st.stop()

    if st.button("🔍 Analyze Resume"):
        # Prepare request
        api_url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "llama3-70b-8192",
            "messages": [
                {
                    "role": "system",
                    "content": "You are a professional resume reviewer. Give honest and practical suggestions to improve resumes for data science and tech jobs."
                },
                {
                    "role": "user",
                    "content": resume_text.strip()[:3000]  # Limiting to 3000 chars
                }
            ],
            "temperature": 0.7
        }

        # Make API call
        with st.spinner("Analyzing resume..."):
            try:
                response = requests.post(api_url, headers=headers, json=payload)
                result = response.json()
                message = result['choices'][0]['message']['content']
                st.success("✅ Analysis complete:")
                st.markdown(message)
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
