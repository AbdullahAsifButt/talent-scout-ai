import pandas as pd
import random

# 1. Load your current dataset
try:
    data = []
    # Use 'utf-8-sig' to handle potential BOM characters
    with open("massive_interview_dataset.csv", "r", encoding="utf-8-sig") as f:
        lines = f.readlines()

    print(f"📂 Found {len(lines)} lines in file. Parsing...")

    for line in lines:
        # 1. Clean the line: Remove whitespace, trailing commas, and quotes
        clean_line = line.strip().rstrip(",")

        # 2. Split by pipe '|'
        parts = clean_line.split("|")

        # 3. Validation
        if len(parts) >= 5:  # Use >= to be safe against extra pipes in text
            # Reconstruct if text contained pipes, but ensure we get the last part as score
            topic = parts[0]
            question = parts[1]
            ref = parts[2]
            cand = parts[3]
            # The score is always the LAST element
            score_str = parts[-1]

            # --- THE FIX IS HERE ---
            # Remove quotes, spaces, and trailing commas from the score string
            clean_score = score_str.replace('"', "").replace("'", "").strip()

            try:
                # Check if it's a number (filters out the header row)
                float(clean_score)
                # Store the CLEAN score
                data.append([topic, question, ref, cand, clean_score])
            except ValueError:
                continue  # Skip header or bad rows

    print(f"✅ Successfully loaded {len(data)} clean rows.")

except Exception as e:
    print(f"❌ Error reading file: {e}")
    exit()

if len(data) == 0:
    print("⚠️ No valid data found! Check your CSV format.")
    exit()

# 2. Define "Augmentation" Templates
templates = [
    "Can you explain {topic}?",
    "Describe {topic} in your own words.",
    "What do you know about {topic}?",
    "In the context of {category}, what is {topic}?",
    "Technical check: {topic}. Go.",
]

# 3. Generate New Rows
target_count = 2000
current_count = len(data)
new_rows = []

print(f"🚀 Expanding from {current_count} to {target_count} rows...")

while len(data) + len(new_rows) < target_count:
    # Pick a random existing valid row
    original = random.choice(data)
    # original = [Topic, Question, Ref, Cand, Score]

    topic_cat = original[0]
    question_text = original[1]
    ref_ans = original[2]
    cand_ans = original[3]
    score = float(original[4])  # Now safe because we cleaned it above

    # STRATEGY A: FLIP THE SCORE (Bad -> Good)
    if score < 0.5:
        # New Pair: Question | Ref | Ref (Perfect Match) | 1.0
        new_row = [topic_cat, question_text, ref_ans, ref_ans, "1.0"]
        new_rows.append(new_row)

    # STRATEGY B: GOOD VARIATION (Shorten answer)
    elif score > 0.8:
        # Create a "Good but short" answer
        short_ans = " ".join(ref_ans.split()[:10]) + "..."
        new_row = [topic_cat, question_text, ref_ans, short_ans, "0.8"]
        new_rows.append(new_row)

    # STRATEGY C: TOTAL FAIL (Wrong Topic)
    else:
        random_other = random.choice(data)
        if random_other[0] != topic_cat:
            # Question: Python | Answer: SQL (Score 0)
            new_row = [topic_cat, question_text, ref_ans, random_other[2], "0.0"]
            new_rows.append(new_row)

# 4. Save the Massive File
all_data = data + new_rows
print(f"✅ Generated {len(all_data)} total rows.")

with open("massive_interview_dataset_FINAL.csv", "w", encoding="utf-8") as f:
    for row in all_data:
        f.write("|".join(row) + "\n")

print("💾 Saved to 'massive_interview_dataset_FINAL.csv'")
