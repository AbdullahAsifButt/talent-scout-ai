import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Force reload environment variables
load_dotenv(override=True)

# Debug: Print key status to terminal (hidden in UI)
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("❌ ERROR: GOOGLE_API_KEY not found in .env file")
else:
    print(f"✅ API Key loaded: {api_key[:5]}...******")

genai.configure(api_key=api_key)


def clean_json_response(text):
    """
    Cleans common AI formatting mistakes to ensure valid JSON.
    """
    # Remove markdown code blocks
    text = text.replace("```json", "").replace("```", "").strip()

    # Sometimes AI adds a preamble, so find the first '{' and last '}'
    start_idx = text.find("{")
    end_idx = text.rfind("}")

    if start_idx != -1 and end_idx != -1:
        text = text[start_idx : end_idx + 1]

    return text


def analyze_resume(text):
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""
    You are an expert technical recruiter. Analyze the following resume text.
    
    Extract these 3 fields:
    1. "skills": A list of technical skills (languages, frameworks, tools).
    2. "years_experience": An integer estimate of total experience (return 0 if unknown).
    3. "summary": A 1-sentence professional summary.

    Resume Text:
    {text}
    
    Return ONLY valid JSON.
    """

    try:
        response = model.generate_content(prompt)
        print("🔍 AI Raw Response:", response.text)  # Debug print

        cleaned_text = clean_json_response(response.text)
        return json.loads(cleaned_text)

    except Exception as e:
        print(f"❌ AI Extraction Error: {e}")
        return {
            "skills": ["Manual Review Needed"],
            "years_experience": 0,
            "summary": f"Error: {str(e)}",
        }


def generate_questions(skills, experience_level):
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""
    Generate 3 technical interview questions for a candidate with skills: {skills}.
    Experience level: {experience_level} years.
    
    Return ONLY a JSON list of strings. Example: ["Q1", "Q2"]
    """

    try:
        response = model.generate_content(prompt)
        text = response.text.replace("```json", "").replace("```", "").strip()

        # Handle list brackets
        start = text.find("[")
        end = text.rfind("]")
        if start != -1 and end != -1:
            text = text[start : end + 1]

        return json.loads(text)
    except Exception as e:
        print(f"❌ Question Generation Error: {e}")
        return [
            "Could not generate specific questions.",
            "Tell me about your experience.",
        ]
