import google.generativeai as genai
import pandas as pd
import os
import time
from dotenv import load_dotenv

load_dotenv(override=True)
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


def generate_universal_dataset():
    model = genai.GenerativeModel("gemini-2.5-flash")

    # 1. Broaden the Scope (The "Universal" Fix)
    domains = {
        "Computer Science": ["React Hooks", "Python Lists", "SQL Joins"],
        "Business (BBA)": ["SWOT Analysis", "4 Ps of Marketing", "Balance Sheet"],
        "Project Management": [
            "Agile vs Waterfall",
            "Risk Mitigation",
            "Stakeholder Management",
        ],
        "General Knowledge": ["Photosynthesis", "Supply and Demand", "Thermodynamics"],
    }

    all_data = []

    print("🚀 Generating Universal Semantic Dataset...")

    for domain, topics in domains.items():
        for topic in topics:
            print(f"   -> Mining {domain}: {topic}...")

            prompt = f"""
            Generate 5 pairs of "Question", "Reference Answer", and "Candidate Answer" about: {topic}.
            
            We are training an AI to grade answers based on similarity.
            
            1. "Reference Answer": The perfect, textbook definition.
            2. "Candidate Answer": A student's attempt.
            3. "Score": 0.0 to 1.0 (How close is the Candidate to the Reference?)
            
            Include:
            - Paraphrased Correct Answers (Score 0.8-1.0) -> Different words, same meaning.
            - Vague/Partial Answers (Score 0.4-0.6) -> Missing key details.
            - Wrong Answers (Score 0.0) -> Completely incorrect.
            
            Format: question|reference_answer|candidate_answer|score
            """

            try:
                response = model.generate_content(prompt)
                lines = response.text.strip().split("\n")
                for line in lines:
                    if "|" in line and len(line.split("|")) == 4:
                        all_data.append(line.split("|"))
                time.sleep(1)
            except Exception as e:
                print(f"Error: {e}")

    # Save
    df = pd.DataFrame(all_data, columns=["question", "reference", "candidate", "score"])
    df.to_csv("universal_interview_data.csv", index=False)
    print(f"✅ Generated {len(df)} universal training pairs.")


if __name__ == "__main__":
    generate_universal_dataset()
