import glob
import os

# matches = glob.glob(os.path.join("/tmp/lancedb", "docs*"))
# print(matches)
# print(os.path.isfile(matches[0]))
# print(os.path.basename(matches[0]).startswith("docs"))
# print('000')
# print(matches[0].split('/')[-1].startswith('docs'))
# print(any(os.path.isfile(m) and os.path.basename(m).startswith("docs") for m in matches))


import lancedb
import pandas as pd

# Connect to LanceDB
db = lancedb.connect("/tmp/lancedb")  # or your path
table = db.open_table("docs")

# Convert LanceDB table to pandas DataFrame
df = table.to_pandas()

# Check which rows in 'text' contain the word "lambda"
mask = df["text"].str.contains(r"\bWatchdog\b", case=False, na=False)

# Filter rows that contain the word
matching_rows = df[mask]

print(matching_rows)
