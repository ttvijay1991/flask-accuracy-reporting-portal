#Create database and tables.

import sqlite3
from config import DATABASE


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Files Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Files(

        File_ID INTEGER PRIMARY KEY AUTOINCREMENT,

        File_Name TEXT UNIQUE,

        Client TEXT,

        Report_Date TEXT,

        Imported_On TEXT,
        
        Status TEXT,
        
        Total_Rows INTEGER
        

    )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()