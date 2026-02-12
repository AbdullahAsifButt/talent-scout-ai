import streamlit as st
from supabase import create_client, Client
import PyPDF2
import os
from dotenv import load_dotenv
from ai_engine import analyze_resume, generate_questions

# Load environment variables
load_dotenv()
url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

# Initialize Supabase
supabase: Client = create_client(url, key)

st.set_page_config(page_title="TalentScout AI", layout="wide")

st.title("🤖 TalentScout AI")
st.subheader("Autonomous Technical Interviewer")

# Sidebar for navigation
with st.sidebar:
    st.header("Project Controls")
    st.info("Status: System Active")
    if st.button("Reset Database (Debug)"):
        st.warning("Feature coming soon")

# Main Area: Resume Upload
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("### 1. Upload Candidate Resume")
    uploaded_file = st.file_uploader("Upload a PDF Resume", type="pdf")

    if uploaded_file is not None:
        # 1. Read PDF
        reader = PyPDF2.PdfReader(uploaded_file)
        resume_text = ""
        for page in reader.pages:
            resume_text += page.extract_text()

        st.success("✅ PDF Read Successfully")

        # Preview Text
        with st.expander("View Extracted Text"):
            st.text(resume_text[:500] + "...")

        # 2. Upload to Supabase
        candidate_name = st.text_input(
            "Candidate Name (Optional)", "Anonymous Candidate"
        )

        if st.button("Process Candidate"):
            with st.spinner("Analyzing Resume with AI Agent..."):
                # 1. AI Extraction
                profile_data = analyze_resume(resume_text)
                st.toast("Skills Extracted!")

                # 2. Generate Questions immediately (for the interviewer agent to use later)
                interview_questions = generate_questions(
                    profile_data["skills"], profile_data["years_experience"]
                )
                # 3. Save everything to Supabase
                try:
                    data, count = (
                        supabase.table("candidates")
                        .insert(
                            {
                                "name": candidate_name,
                                "resume_text": resume_text,
                                "skills": profile_data,  # Storing the full JSON profile
                                "status": "ready",
                            }
                        )
                        .execute()
                    )

                    st.success(f"Candidate {candidate_name} processed!")
                    st.markdown("### 🧠 AI Analysis")
                    st.json(profile_data)

                    st.markdown("### 📝 Suggested Questions")
                    for q in interview_questions:
                        st.write(f"- {q}")
                except Exception as e:
                    st.error(f"Database Error: {e}")

with col2:
    st.markdown("### 2. Interview Status")
    # Fetch recent candidates
    response = (
        supabase.table("candidates")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )

    if response.data:
        for candidate in response.data:
            with st.container(border=True):
                st.markdown(f"**{candidate.get('name', 'Unknown')}**")
                st.caption(f"ID: {candidate['id']}")
                st.markdown(f"Status: `{candidate['status']}`")
                if st.button(f"Start Interview", key=candidate["id"]):
                    st.toast("Interview Agent Initializing... (Coming Day 4)")
    else:
        st.info("No candidates found.")
