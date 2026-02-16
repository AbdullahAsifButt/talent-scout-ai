import pandas as pd
import csv

file_path = "massive_interview_dataset.csv"

print(f"🔍 Inspecting {file_path}...")

try:
    # 1. Read Raw Lines to check file length
    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
        print(f"📊 Total Lines in file: {len(lines)}")
        print(f"   First line: {lines[0].strip()}")
        print(f"   Last line:  {lines[-1].strip()}")

    # 2. Try to parse it carefully
    # We use python engine to be more robust against mixed delimiters
    df = pd.read_csv(
        file_path, sep="|", on_bad_lines="skip", engine="python", header=None
    )

    # 3. Rename columns manually (ignoring the comma-header row if it exists)
    # We suspect the first row might be the comma-header, so we name columns blindly first
    df.columns = ["topic", "question", "reference", "candidate", "score"]

    # 4. Show what the raw data looks like before cleaning
    print("\n--- Raw Data Sample (First 3 rows) ---")
    print(df.head(3))

    # 5. Test the Cleanup Logic
    # Remove rows where score is not a number
    # FIX: We .strip() strings first to remove spaces!
    valid_rows = df[
        df["score"].astype(str).str.strip().str.replace(".", "", 1).str.isdigit()
    ]

    print("\n--- Diagnosis ---")
    print(f"✅ Readable Rows: {len(df)}")
    print(f"✅ Valid Graded Rows: {len(valid_rows)}")
    print(f"❌ Rows Dropped: {len(df) - len(valid_rows)}")

except Exception as e:
    print(f"❌ Critical Error reading file: {e}")
