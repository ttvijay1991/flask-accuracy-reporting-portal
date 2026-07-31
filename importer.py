#Read Excel files and insert data.
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path
from report import generate_report_summary
import pandas as pd

from config import INPUT_FOLDER, BACKUP_FOLDER
from database import get_connection,create_summarytable
from utils import get_client, get_report_date,clean_columns

def import_files():

    # Get all Excel files from the Input folder
    excel_files = list(INPUT_FOLDER.glob("*.xlsx"))

    # Check if the folder contains any Excel files
    if not excel_files:
        print("No Excel files found.")
        return

    print(f"{len(excel_files)} Excel file(s) found.\n")

    # Process one file at a time
    for file in excel_files:

        print("=" * 60)
        print(f"Processing : {file.name}")
        print("=" * 60)

        if file_exists(file.name):
            print("File already imported. Skipping...\n")
            continue

        print("New file found. Continue importing...\n")

        create_summarytable()

        df = pd.read_excel(file)

        df = clean_columns(df)
        if "IR_Results" in df.columns and "IR_Results1" in df.columns:
            df["Recognition_Status"] = (
                (
                        df["IR_Results"].fillna("").astype(str).str.strip().str.lower()
                        ==
                        df["IR_Results1"].fillna("").astype(str).str.strip().str.lower()
                )
            )#.astype(int)
        else:
            print("IR_Results or IR_Results1 column not found.")
            df["Recognition_Status"] = False


        client = get_client(file.name)
        create_report_table(df)
        report_date = get_report_date(file.name)

        total_rows = len(df)

        file_id = insert_file(
            file.name,
            client,
            report_date,
            total_rows
        )

        print(f"Inserted File_ID : {file_id}")
        df.insert(0, "File_ID", file_id)
        # Database connection
        conn = get_connection()
        cursor = conn.cursor()

        # Prepare INSERT statement
        columns = ",".join([f'"{col}"' for col in df.columns])

        placeholders = ",".join(["?"] * len(df.columns))

        sql = f"""
                INSERT INTO Report_Data
                ({columns})
                VALUES
                ({placeholders})
                """

        # Convert dataframe to list of tuples
        data = [tuple(row) for row in df.itertuples(index=False, name=None)]

        # Insert all rows
        cursor.executemany(sql, data)

        # Save changes
        conn.commit()

        print(f"{cursor.rowcount} rows inserted.")
        conn.close()

        shutil.move(
            str(file),
            str(BACKUP_FOLDER / file.name)
        )

        print("File moved to Backup.\n")

        generate_report_summary(file_id)

def file_exists(file_name):
    """
    Check whether the file is already imported.
    Returns True if found, otherwise False.
    """

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT 1
        FROM Files
        WHERE File_Name = ?
    """, (file_name,))

    result = cursor.fetchone()

    conn.close()

    return result is not None

def insert_file(file_name, client, report_date, total_rows):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO Files(
            File_Name,
            Client,
            Report_Date,
            Imported_On,
            Status,
            Total_Rows
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """,
    (
        file_name,
        client,
        report_date,
        datetime.now(),
        "Imported",
        total_rows
    ))

    conn.commit()

    file_id = cursor.lastrowid

    conn.close()

    return file_id


def get_sqlite_type(dtype):
    """
    Convert Pandas data type to SQLite data type.
    """

    dtype = str(dtype)

    if dtype.startswith("int"):
        return "INTEGER"

    elif dtype.startswith("float"):
        return "INTEGER"

    elif dtype.startswith("bool"):
        return "INTEGER"

    elif "datetime" in dtype:
        return "TEXT"

    else:
        return "TEXT"


def create_report_table(df):

    conn = get_connection()
    cursor = conn.cursor()

    columns = []

    for column in df.columns:

        db_column = column

        # Reserved column names
        if db_column.upper() == "Group_Id1":
            db_column = "Group_Id_After"

        elif db_column.upper() == "Block_ID1":
            db_column = "Block_ID_After"

        elif db_column.upper() == "Shelf1":
            db_column = "Shelf_After"

        elif db_column.upper() == "Column1":
            db_column = "Column_After"

        elif db_column.upper() == "BStack1":
            db_column = "Stack_After"

        elif db_column.upper() == "IR_Results1":
            db_column = "IR_Results_After"

        sqlite_type = get_sqlite_type(df[column].dtype)

        columns.append(f'"{db_column}" {sqlite_type}')

    sql = (f"""
    CREATE TABLE IF NOT EXISTS Report_Data(

        No INTEGER PRIMARY KEY AUTOINCREMENT,
        File_ID INTEGER,

        {",".join(columns)}

    )
    """)
    print(sql)

    cursor.execute(sql)

    conn.commit()
    conn.close()
