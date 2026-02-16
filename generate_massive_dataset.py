import google.generativeai as genai
import pandas as pd
import os
import time
import random
from dotenv import load_dotenv

# Load API Key
load_dotenv(override=True)
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# File to save data to
OUTPUT_FILE = "massive_interview_dataset.csv"


def get_huge_topic_list():
    """Returns a massive list of topics across all disciplines."""
    return [
        # --- COMPUTER SCIENCE ---
        "Python Data Structures",
        "Python Decorators & Generators",
        "Python Concurrency",
        "React Hooks & Lifecycle",
        "React State Management (Redux/Context)",
        "Next.js Rendering",
        "SQL Joins & Normalization",
        "NoSQL vs SQL",
        "Database Indexing",
        "REST API Design",
        "GraphQL vs REST",
        "Microservices Architecture",
        "Docker & Kubernetes",
        "CI/CD Pipelines",
        "AWS Basics (EC2, S3, Lambda)",
        "Git Branching & Merging",
        "Cybersecurity (OWASP Top 10)",
        "Encryption & Hashing",
        "Machine Learning Basics",
        "Deep Learning (CNNs/RNNs)",
        "NLP & LLMs",
        # --- BUSINESS & MANAGEMENT ---
        "SWOT Analysis",
        "Porter's Five Forces",
        "Marketing Mix (4Ps)",
        "Financial Statements (Balance Sheet, P&L)",
        "ROI & ROE Analysis",
        "Agile vs Waterfall",
        "Scrum Methodologies",
        "Stakeholder Management",
        "Supply Chain Logistics",
        "Risk Management Strategies",
        # --- ENGINEERING (NON-CS) ---
        "Thermodynamics Laws",
        "Circuit Analysis (Ohm's Law)",
        "Stress vs Strain",
        "Fluid Dynamics",
        "Control Systems (PID)",
        "Project Lifecycle",
        # --- SOFT SKILLS & BEHAVIORAL ---
        "Conflict Resolution",
        "Time Management Techniques",
        "Leadership Styles",
        "Active Listening",
        "Critical Thinking",
        "Team Collaboration",
        # --- GENERAL KNOWLEDGE ---
        "Scientific Method",
        "Basic Statistics (Mean/Median/Mode)",
        "Research Methodologies",
    ]


def generate_massive_dataset():
    model = genai.GenerativeModel("gemini-2.5-pro")
    topics = get_huge_topic_list()

    print(f"🚀 Starting Massive Data Generation Pipeline...")
    print(f"📚 Topics to process: {len(topics)}")
    print(f"💾 Saving incrementally to: {OUTPUT_FILE}")
    print("-" * 50)

    total_generated = 0

    # Check if file exists to write header
    if not os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write("topic,question,reference_answer,candidate_answer,score\n")

    for i, topic in enumerate(topics):
        print(f"[{i+1}/{len(topics)}] Mining topic: {topic}...")

        # We ask for 15 pairs per topic (approx 50 topics * 15 = 750 rows)
        # You can increase this number to 20 or 30 for a larger dataset.
        prompt = f"""
        Generate 30 diverse interview Q&A pairs about: {topic}.
        
        We are building a Grading AI. We need diverse answers:
        - 10 Pairs: PERFECT Reference vs PERFECT Candidate (Score 1.0)
        - 10 Pairs: PERFECT Reference vs OKAY/VAGUE Candidate (Score 0.5)
        - 10 Pairs: PERFECT Reference vs WRONG Candidate (Score 0.0)
        
        Format as CSV lines (NO HEADER):
        {topic}|Question Text|Reference Answer Text|Candidate Answer Text|Score
        
        Rules:
        1. Use '|' as the delimiter.
        2. Score must be 0.0, 0.5, or 1.0.
        3. No markdown. No intro text.
        """

        try:
            response = model.generate_content(prompt)
            lines = response.text.strip().split("\n")

            new_rows = []
            for line in lines:
                parts = line.split("|")
                if len(parts) == 5:
                    new_rows.append(line)

            # Append to file IMMEDIATELY (Checkpointing)
            with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
                for row in new_rows:
                    f.write(f"{row}\n")

            count = len(new_rows)
            total_generated += count
            print(f"   ✅ Saved {count} rows. Total: {total_generated}")

            # Sleep to respect API limits (Free tier has limits!)
            time.sleep(5)

        except Exception as e:
            print(f"   ⚠️ Error on {topic}: {e}")
            time.sleep(60)  # Wait longer if we hit an error (likely rate limit)

    print("-" * 50)
    print(f"🎉 DONE! Generated {total_generated} rows in {OUTPUT_FILE}")


if __name__ == "__main__":
    generate_massive_dataset()
