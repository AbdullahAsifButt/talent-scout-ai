from grader import grade_answer

print("\n--- 🧪 Testing Your Custom AI Model ---\n")

# Scenario: The question is about React
correct_answer = "React uses a Virtual DOM to optimize rendering performance by minimizing direct DOM manipulation."

# Case 1: A good answer (different words, same meaning)
candidate_good = "React improves speed by using a virtual DOM representation instead of updating the real DOM constantly."
score_1 = grade_answer(correct_answer, candidate_good)
print(f"✅ Good Answer Score: {score_1}% (Should be high, >70%)")

# Case 2: A bad answer (completely wrong)
candidate_bad = "React is a database used for storing user passwords."
score_2 = grade_answer(correct_answer, candidate_bad)
print(f"❌ Bad Answer Score:  {score_2}% (Should be low, <30%)")
