import os
from crewai import Agent, Task, Crew
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import TalentScoutTools  # Import your new tool

# Setup Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    verbose=True,
    temperature=0.6,
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)


class TalentScoutAgents:
    def recruiter_agent(self):
        return Agent(
            role="Senior Technical Recruiter",
            goal="Analyze resumes and generate targeted technical interview questions with answer keys.",
            backstory="""You are an elite recruiter. You create rigorous technical exams. 
            For every question you ask, you MUST know the correct answer beforehand.""",
            verbose=True,
            llm=llm,
        )

    def grader_agent(self):
        return Agent(
            role="Lead Engineer",
            goal='Evaluate technical answers using the "Grade with Trained Model" tool.',
            backstory="""You are a strict Technical Interviewer. 
            You do NOT guess scores. You ALWAYS use the tool provided to calculate the exact similarity score.
            Your feedback is based on that score.""",
            verbose=True,
            tools=[TalentScoutTools.grade_with_model],  # Giving the agent the tool
            llm=llm,
        )


class TalentScoutTasks:

    def screening_task(self, agent, resume_text):
        return Task(
            description=f"""
            Analyze the resume: "{resume_text}"
            
            1. Create 3 highly technical interview questions based on their skills.
            2. For EACH question, generate the "Reference Answer" (the key points a correct candidate MUST mention).
            
            Return ONLY a Python List of Dictionaries. 
            Format:
            [
                {{"question": "Explain the difference between TCP and UDP.", "reference_answer": "TCP is connection-oriented and reliable; UDP is connectionless and faster but unreliable."}},
                {{"question": "...", "reference_answer": "..."}}
            ]
            """,
            agent=agent,
            expected_output="A Python list of dictionaries with 'question' and 'reference_answer' keys.",
        )

    def grading_task(self, agent, question, reference_answer, user_answer):
        return Task(
            description=f"""
            Evaluate this interview turn:
            Question: "{question}"
            Correct Reference Answer: "{reference_answer}"
            Candidate Answer: "{user_answer}"
            
            1. Use the 'Grade with Trained Model' tool to compare the Candidate Answer vs the Reference Answer.
            2. Based on the numeric score returned by the tool, provide feedback.
            
            Return ONLY a JSON object:
            {{
                "score": <insert the integer score from the tool>,
                "feedback": "<text feedback explaining the score>",
                "next_question": "<generate a follow-up or new question>"
            }}
            """,
            agent=agent,
            expected_output="JSON object with score, feedback, and next_question.",
        )
