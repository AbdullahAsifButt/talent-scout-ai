from sentence_transformers import SentenceTransformer, util

# Load the model ONCE when the app starts
try:
    print("🧠 Loading Local AI Model...")
    model = SentenceTransformer("./talent_scout_grader")
    print("✅ Model Loaded!")
except Exception:
    print("⚠️ Local model not found, downloading base model...")
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def grade_answer(reference_answer, candidate_answer):
    """
    Returns a score between 0 and 100 based on semantic similarity.
    """
    # 1. Encode both answers into vectors
    embeddings = model.encode([reference_answer, candidate_answer])

    # 2. Calculate Cosine Similarity
    score = util.cos_sim(embeddings[0], embeddings[1])[0][0]

    # 3. Convert to percentage (0-100) and CLAMP negatives
    # If score is negative, we set it to 0.0
    final_score = max(0.0, float(score))

    return round(final_score * 100, 2)
