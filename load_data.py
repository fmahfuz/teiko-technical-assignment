import pandas as pd
import sqlite3


# -----------------------------
# 1. Read CSV file
# -----------------------------
df = pd.read_csv("cell-count.csv")


# -----------------------------
# 2. Create SQLite database
# -----------------------------
conn = sqlite3.connect("cell_count.db")
cursor = conn.cursor()


# -----------------------------
# 3. Create tables
# -----------------------------

cursor.execute("""
DROP TABLE IF EXISTS cell_counts
""")

cursor.execute("""
DROP TABLE IF EXISTS samples
""")


cursor.execute("""
CREATE TABLE samples (

    sample TEXT PRIMARY KEY,
    project TEXT,
    subject TEXT,
    condition TEXT,
    age INTEGER,
    sex TEXT,
    treatment TEXT,
    response TEXT,
    sample_type TEXT,
    time_from_treatment_start INTEGER

)
""")


cursor.execute("""
CREATE TABLE cell_counts (

    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sample TEXT,
    population TEXT,
    count INTEGER,

    FOREIGN KEY(sample)
    REFERENCES samples(sample)

)
""")


# -----------------------------
# 4. Load samples table
# -----------------------------

for _, row in df.iterrows():

    cursor.execute("""
    INSERT INTO samples VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (
        row["sample"],
        row["project"],
        row["subject"],
        row["condition"],
        row["age"],
        row["sex"],
        row["treatment"],
        row["response"],
        row["sample_type"],
        row["time_from_treatment_start"]
    ))



# -----------------------------
# 5. Load cell_counts table
# -----------------------------

cell_types = [
    "b_cell",
    "cd8_t_cell",
    "cd4_t_cell",
    "nk_cell",
    "monocyte"
]


for _, row in df.iterrows():

    for cell_type in cell_types:

        cursor.execute("""
        INSERT INTO cell_counts
        (
            sample,
            population,
            count
        )
        VALUES (?, ?, ?)
        """,
        (
            row["sample"],
            cell_type,
            row[cell_type]
        ))


# -----------------------------
# 6. Save database
# -----------------------------

conn.commit()
conn.close()


print("Database created successfully!")
print("Loaded samples:", len(df))
print("Loaded cell count records:", len(df)*5)