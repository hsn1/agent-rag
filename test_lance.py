import lancedb

def inspect_txt_sources(db_path="/tmp/lancedb", table_name="docs"):
    # Connect to LanceDB
    db = lancedb.connect(db_path)
    table = db.open_table(table_name)

    # Convert to pandas for easier filtering
    df = table.to_pandas()

    # Filter rows where "source" contains ".txt"
    txt_rows = df[df["text"].str.contains("Eiffel", case=False, na=False)]

    if txt_rows.empty:
        print("No .txt sources found.")
    else:
        print("=== .txt Sources Found ===")
        print(txt_rows[["source", "text"]].head(20))  # limit to first 20 rows

if __name__ == "__main__":
    inspect_txt_sources()
