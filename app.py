import streamlit as st
from supabase import create_client, Client
import PyPDF2
import os
from dotenv import load_dotenv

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
            with st.spinner("Uploading to Supabase..."):
                data, count = (
                    supabase.table("candidates")
                    .insert(
                        {
                            "name": candidate_name,
                            "resume_text": resume_text,
                            "status": "pending",
                        }
                    )
                    .execute()
                )

                st.success(f"Candidate {candidate_name} added to Database!")
                st.json(data)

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
