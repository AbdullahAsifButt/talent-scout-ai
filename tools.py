from crewai_tools import tool
from local_grader import grade_answer


class TalentScoutTools:

    @tool("Grade with Trained Model")
    def grade_with_model(reference_answer: str, user_answer: str):
        """
        Uses the local AI model to grade the answer mathematically.
        Useful for getting an objective score (0-100) on how close the user's answer is to the reference.
        """
        try:
            # Ensure inputs are strings
            ref = str(reference_answer)
            ans = str(user_answer)

            # Call the local python function
            score = grade_answer(ref, ans)

            return f"{score}"
        except Exception as e:
            return f"Error grading: {str(e)}"
