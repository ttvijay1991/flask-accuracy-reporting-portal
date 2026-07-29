#Extract client name and report date
import os
import re
from datetime import datetime
import pandas as pd

def get_client(filename):

    name = os.path.splitext(filename)[0]

    client1 = name.split(" ")[0]
    client = client1.split("-IOT")[0]

    if "Cold" in name:
        client += " Cold"

    return client


def get_report_date(filename):
    print(filename)
    match = re.search(r'(\d+)(st|nd|rd|th)\s+([A-Za-z]+)', filename)

    if not match:
        return None

    day = match.group(1)
    month = match.group(3)

    year = datetime.now().year

    date_string = f"{day} {month} {year}"

    report_date = datetime.strptime(date_string, "%d %B %Y")

    return report_date.strftime("%Y-%m-%d")

def clean_columns(df):
    """
    Clean Excel column names before creating the database table.

    - Replace blank/Unnamed columns
    - Remove extra spaces
    - Replace spaces with underscores
    - Remove special characters
    - Ensure unique column names
    """

    cleaned_columns = []
    used_columns = set()

    for i, col in enumerate(df.columns):

        # Convert to string
        col = str(col).strip()

        # Replace blank or unnamed columns
        if pd.isna(col) or col.startswith("Unnamed") or col == "":
            col = f"Column_{i}"

        # Replace spaces with underscores
        col = col.replace(" ", "_")

        # Remove special characters
        col = re.sub(r'[^A-Za-z0-9_]', '', col)

        # Column name cannot start with a number
        if col and col[0].isdigit():
            col = f"C_{col}"

        # Ensure uniqueness
        original_name = col


        while col in used_columns:
            col = f"{original_name}_after"



        used_columns.add(col)
        cleaned_columns.append(col)

    df.columns = cleaned_columns
    # if "ID" in df:
    #     df.rename(columns={"ID": "Scene_ID"}, inplace=True)


    return df

