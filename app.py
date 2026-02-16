import streamlit as st
from supabase import create_client, Client
import PyPDF2
import os
import json
from dotenv import load_dotenv
from ai_engine import analyze_resume, generate_questions
from local_grader import grade_answer  # <--- Importing your new brain

# Load environment variables
load_dotenv(override=True)
url = os.environ.get("SUPABASE_URL")
key = os.environ.get("SUPABASE_KEY")

supabase: Client = create_client(url, key)

st.set_page_config(page_title="TalentScout AI", layout="wide")

# --- SESSION STATE (Memory) ---
if "interview_active" not in st.session_state:
    st.session_state.interview_active = False
if "current_question_index" not in st.session_state:
    st.session_state.current_question_index = 0
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "questions" not in st.session_state:
    st.session_state.questions = []
if "total_score" not in st.session_state:
    st.session_state.total_score = 0

st.title("🤖 TalentScout AI")

# Sidebar
with st.sidebar:
    st.header("Project Controls")
    if st.button("Reset Interview"):
        st.session_state.interview_active = False
        st.session_state.chat_history = []
        st.session_state.current_question_index = 0
        st.session_state.total_score = 0
        st.rerun()

import plotly.express as px
import pandas as pd

# --- VIEW 1: DASHBOARD ---
if not st.session_state.interview_active:
    st.subheader("📊 HR Analytics Dashboard")

    # Create Tabs
    tab1, tab2 = st.tabs(["📈 Metrics & Charts", "📂 Candidate Management"])

    # --- TAB 1: ANALYTICS ---
    with tab1:
        # Fetch Data
        cand_response = supabase.table("candidates").select("*").execute()
        int_response = supabase.table("interviews").select("*").execute()

        if cand_response.data and int_response.data:
            df_cand = pd.DataFrame(cand_response.data)
            df_int = pd.DataFrame(int_response.data)

            # Merge to get Name + Score in one table
            # We match 'id' from candidates to 'candidate_id' from interviews
            if not df_int.empty:
                df_merged = pd.merge(
                    df_int, df_cand, left_on="candidate_id", right_on="id", how="inner"
                )

                # Top Stats
                c1, c2, c3 = st.columns(3)
                c1.metric("Total Candidates", len(df_cand))
                c2.metric("Interviews Completed", len(df_int))
                avg_score = df_int["technical_score"].mean()
                c3.metric("Avg Technical Score", f"{avg_score:.1f}%")

                # Bar Chart
                st.markdown("### 🏆 Top Performers")
                df_sorted = df_merged.sort_values(
                    by="technical_score", ascending=False
                ).head(10)

                fig = px.bar(
                    df_sorted,
                    x="name",
                    y="technical_score",
                    color="technical_score",
                    labels={"technical_score": "Score (%)", "name": "Candidate"},
                    title="Leaderboard",
                    range_y=[0, 100],
                    color_continuous_scale="Bluered",
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No interviews completed yet.")
        else:
            st.info("No data found in database.")

    # --- TAB 2: MANAGEMENT (Upload & Start) ---
    with tab2:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("### 1. Upload New Resume")
            uploaded_file = st.file_uploader("Upload PDF", type="pdf")

            if uploaded_file is not None:
                reader = PyPDF2.PdfReader(uploaded_file)
                resume_text = ""
                for page in reader.pages:
                    resume_text += page.extract_text()

                st.success("✅ PDF Loaded")
                candidate_name = st.text_input("Candidate Name", "Anonymous")

                if st.button("Process & Add to Queue"):
                    with st.spinner("AI Agent is reading resume..."):
                        profile = analyze_resume(resume_text)
                        supabase.table("candidates").insert(
                            {
                                "name": candidate_name,
                                "resume_text": resume_text,
                                "skills": profile,
                                "status": "ready",
                            }
                        ).execute()
                        st.success("Done! Saved to Supabase.")
                        st.rerun()

        with col2:
            st.markdown("### 2. Ready for Interview")
            # Fetch candidates again to show list
            response = (
                supabase.table("candidates")
                .select("*")
                .order("created_at", desc=True)
                .execute()
            )
            if response.data:
                for c in response.data:
                    with st.container(border=True):
                        c1, c2 = st.columns([3, 1])
                        c1.write(f"**{c['name']}**")
                        if c2.button(f"Start", key=c["id"]):
                            st.session_state.candidate_id = c["id"]
                            st.session_state.interview_active = True

                            skills = c["skills"].get("skills", [])
                            st.session_state.questions = generate_questions(skills, 0)

                            welcome = f"Hello {c['name']}. I am your AI interviewer. Let's begin. {st.session_state.questions[0]}"
                            st.session_state.chat_history = [
                                {"role": "assistant", "content": welcome}
                            ]
                            st.session_state.current_question_index = 0
                            st.session_state.total_score = 0
                            st.rerun()

# --- VIEW 2: INTERVIEW ROOM ---
else:
    st.subheader("🎙️ Live Interview")

    # Progress Bar
    q_idx = st.session_state.current_question_index
    total_q = len(st.session_state.questions)
    st.progress((q_idx / total_q) if total_q > 0 else 0)

    # Display Chat
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Input Area
    user_ans = st.chat_input("Type your answer...")

    if user_ans:
        # 1. Display User Answer
        st.session_state.chat_history.append({"role": "user", "content": user_ans})
        with st.chat_message("user"):
            st.write(user_ans)

        # 2. GRADE IT (Using your Local Model)
        current_q = st.session_state.questions[q_idx]

        # In a real app, we would have a "Reference Answer" hidden.
        # For this demo, we grade 'Relevance' by comparing Q vs A.
        # (Or you can ask Gemini to generate the reference on the fly).
        score = grade_answer(current_q, user_ans)

        st.session_state.total_score += score
        st.toast(f"AI Score: {score}%")  # Show score briefly

        # 3. Next Question
        st.session_state.current_question_index += 1

        if st.session_state.current_question_index < total_q:
            next_q = st.session_state.questions[st.session_state.current_question_index]
            st.session_state.chat_history.append(
                {"role": "assistant", "content": next_q}
            )
            with st.chat_message("assistant"):
                st.write(next_q)
        else:
            # INTERVIEW FINISHED
            final_score = st.session_state.total_score / total_q
            end_msg = f"Interview Complete! Your Technical Score: {final_score:.1f}%"

            st.session_state.chat_history.append(
                {"role": "assistant", "content": end_msg}
            )
            with st.chat_message("assistant"):
                st.success(end_msg)

            # --- 👇 THIS IS THE MISSING PART 👇 ---
            # Only save if we haven't saved already (to prevent duplicates on rerun)
            if "interview_saved" not in st.session_state:
                try:
                    supabase.table("interviews").insert(
                        {
                            "candidate_id": st.session_state.candidate_id,
                            "chat_history": st.session_state.chat_history,
                            "technical_score": final_score,
                            "summary": "Completed via AI Agent",
                        }
                    ).execute()
                    st.toast("✅ Interview Saved to Database!")
                    st.session_state.interview_saved = True
                except Exception as e:
                    st.error(f"Error saving to DB: {e}")
            # --------------------------------------

            if st.button("Return to Dashboard"):
                st.session_state.interview_active = False
                st.session_state.total_score = 0
                st.session_state.current_question_index = 0
                st.session_state.chat_history = []
                # Clear the saved flag for next time
                if "interview_saved" in st.session_state:
                    del st.session_state.interview_saved
                st.rerun()
