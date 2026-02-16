import pandas as pd
from sentence_transformers import SentenceTransformer, InputExample, losses
from torch.utils.data import DataLoader

# --- CONFIGURATION ---
INPUT_FILE = (
    "massive_interview_dataset_FINAL.csv"  # <--- Points to your new massive file
)
MODEL_SAVE_PATH = "talent_scout_grader"
# ---------------------

print(f"🚀 Starting Training on {INPUT_FILE}...")

# 1. Load Data
data = []
try:
    # Use utf-8-sig to handle any hidden BOM characters
    with open(INPUT_FILE, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    print(f"📂 Found {len(lines)} lines. Parsing...")

    for line in lines:
        # Clean and split by pipe
        parts = line.strip().rstrip(",").split("|")

        # We expect 5 parts: Topic, Question, Ref, Cand, Score
        if len(parts) >= 5:
            # The score is always the last item
            score_str = parts[-1].replace('"', "").replace("'", "").strip()

            try:
                score = float(score_str)
                # We only need Reference, Candidate, and Score for training
                # parts[2] = Reference, parts[3] = Candidate
                data.append([parts[2], parts[3], score])
            except ValueError:
                continue

    df = pd.DataFrame(data, columns=["reference", "candidate", "score"])
    print(f"✅ Successfully loaded {len(df)} training pairs.")

except Exception as e:
    print(f"❌ Error reading file: {e}")
    exit()

if len(df) == 0:
    print("⚠️ No valid data found! Check the file content.")
    exit()

# 2. Convert to AI Training Format
train_examples = []
for i, row in df.iterrows():
    train_examples.append(
        InputExample(
            texts=[str(row["reference"]), str(row["candidate"])],
            label=float(row["score"]),
        )
    )

# 3. Initialize the Base Model
# We start fresh from the generic model every time we retrain
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# 4. Train (Fine-Tune)
# Batch size 16 is good for 2000 rows.
# We train for 1 epoch because 2000 rows is plenty for this simple task.
train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=16)
train_loss = losses.CosineSimilarityLoss(model)

print(f"🧠 Fine-tuning model on {len(df)} rows... (This takes ~2-3 mins)")
model.fit(
    train_objectives=[(train_dataloader, train_loss)],
    epochs=1,
    warmup_steps=int(len(df) * 0.1),
)

# 5. Overwrite the Old Model
model.save(MODEL_SAVE_PATH)
print(f"✅ New 'Smart' Model saved to: {MODEL_SAVE_PATH}/")

# 6. Sanity Check
print("\n--- 🧪 New Model Test ---")
test_ref = "React uses a virtual DOM to improve performance."
test_cand_bad = "React is a database for storing user sessions."

saved_model = SentenceTransformer(MODEL_SAVE_PATH)
embeddings = saved_model.encode([test_ref, test_cand_bad])
from sentence_transformers import util

sim = util.cos_sim(embeddings[0], embeddings[1]).item()

print(f"Reference: {test_ref}")
print(f"Bad Answer: {test_cand_bad}")
print(f"Similarity Score: {sim:.4f} (Should be very low, e.g. < 0.2)")
