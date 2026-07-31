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


def create_summarytable():
    conn = get_connection()
    cursor = conn.cursor()

    # Files Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Report_Summary(

    Report_ID INTEGER PRIMARY KEY AUTOINCREMENT,

    File_ID INTEGER,

    Client TEXT,

    Report_Date TEXT,

    Total_Scenes INTEGER,

    Total_Facings INTEGER,

    Total_Error INTEGER,

    Overall_Accuracy REAL,

    Total_Self_Issue_Scenes INTEGER,

    Total_Self_Issue_Facings INTEGER,

    Prod_Gone_To_Empty INTEGER,

    Extra_Detection INTEGER,

    SKU_Missed_Detection INTEGER,

    Shelf_Issue_Percentage REAL,

    Shelf_Facing_Percentage REAL,

    Empty_Percentage REAL,

    Extra_Percentage REAL,

    SKU_Missed_Percentage REAL,

    Adjusted_Error INTEGER,

    Adjusted_Accuracy REAL,

    Created_On TEXT
);
    """)

    conn.commit()
    conn.close()




def get_dashboard(client=None, from_date=None, to_date=None):

    conn = get_connection()

    query = """
        SELECT
            COUNT(*) AS Total_Reports,
            SUM(Total_Scenes) AS Total_Scenes,
            SUM(Total_Facings) AS Total_Facings,
            SUM(Total_Error) AS Total_Error,
            SUM(Total_Self_Issue_Scenes) AS Total_Issue_Scenes,
            SUM(Total_Self_Issue_Facings) AS Total_Self_Issue_Facings,
            SUM(Prod_Gone_To_Empty) AS Prod_Gone_To_Empty,
            SUM(Extra_Detection) AS Extra_Detection,
            SUM(SKU_Missed_Detection) AS SKU_Missed_Detection
        FROM Report_Summary
        WHERE 1=1
    """

    params = []

    if client and client != "All":
        query += " AND Client=?"
        params.append(client)

    if from_date:
        query += " AND Report_Date>=?"
        params.append(from_date)

    if to_date:
        query += " AND Report_Date<=?"
        params.append(to_date)

    summary = conn.execute(query, params).fetchone()

    conn.close()




    summary = dict(summary)
    total_facings = summary["Total_Facings"] or 0
    total_error = summary["Total_Error"] or 0

    if summary["Total_Facings"]:

        summary["Overall_Accuracy"] = round(
            (
                (summary["Total_Facings"]-summary["Total_Error"])
                /
                summary["Total_Facings"]
            )*100,
            2
        )

    else:

        summary["Overall_Accuracy"] = 0

    return summary

def get_clients():

    conn = get_connection()

    clients = conn.execute("""

        SELECT DISTINCT Client

        FROM Files

        ORDER BY Client

    """).fetchall()

    conn.close()

    return clients

def get_recent_reports(client=None, from_date=None, to_date=None):

    conn = get_connection()

    query = """
        SELECT *
        FROM Report_Summary
        WHERE 1=1
    """

    params = []

    if client and client != "All":
        query += " AND Client=?"
        params.append(client)

    if from_date:
        query += " AND Report_Date>=?"
        params.append(from_date)

    if to_date:
        query += " AND Report_Date<=?"
        params.append(to_date)

    query += """
        ORDER BY Report_Date DESC
    """

    reports = conn.execute(query, params).fetchall()

    conn.close()

    return reports

def get_report_details(report_id):

    conn = get_connection()

    report = conn.execute("""

        SELECT *

        FROM Report_Summary

        WHERE Report_ID=?

    """,(report_id,)).fetchone()

    conn.close()

    return report

def get_client_summary(client=None, from_date=None, to_date=None):

    conn = get_connection()

    query = """
    SELECT
        

        f.File_ID,
        f.Client,
        f.Report_Date,
        r.Total_Scenes,
        r.Total_Facings,
        r.Total_Error,
        r.Overall_Accuracy,
        r.Adjusted_Accuracy

    FROM Files f

    JOIN Report_Summary r
    ON f.File_ID=r.File_ID

    WHERE 1=1
    """

    params = []

    if client and client != "All":
        query += " AND f.Client=?"
        params.append(client)

    if from_date:
        query += " AND f.Report_Date>=?"
        params.append(from_date)

    if to_date:
        query += " AND f.Report_Date<=?"
        params.append(to_date)

    query += """
    ORDER BY
        f.Report_Date DESC,
        f.Client
    """

    data = conn.execute(query, params).fetchall()

    conn.close()

    return data


def get_clientdashboard(client=None, from_date=None, to_date=None):

    conn = get_connection()

    query = """
    SELECT

        f.Client,

        SUM(r.Total_Scenes) AS Total_Scenes,
        SUM(r.Total_Facings) AS Total_Facings,
        SUM(r.Total_Error) AS Total_Error,

        SUM(r.Total_Self_Issue_Scenes) AS Total_Self_Issue_Scenes,
        SUM(r.Total_Self_Issue_Facings) AS Total_Self_Issue_Facings,
        SUM(r.Prod_Gone_To_Empty) AS Prod_Gone_To_Empty,
        SUM(r.Extra_Detection) AS Extra_Detection,
        SUM(r.SKU_Missed_Detection) AS SKU_Missed_Detection

    FROM Report_Summary r

    INNER JOIN Files f
        ON r.File_ID = f.File_ID

    WHERE 1=1
    """

    params = []

    if client:
        query += " AND f.Client=?"
        params.append(client)


    if from_date:
        query += " AND f.Report_Date>=?"
        params.append(from_date)

    if to_date:
        query += " AND f.Report_Date<=?"
        params.append(to_date)

    query += """

    GROUP BY f.Client

    ORDER BY f.Client

    """

    rows = conn.execute(query, params).fetchall()

    conn.close()

    result = []

    for row in rows:

        row = dict(row)

        total_facings = row["Total_Facings"] or 0
        total_error = row["Total_Error"] or 0


        adjusted_error = (row["Total_Error"] - row["Total_Self_Issue_Facings"] - row["Extra_Detection"] - row["SKU_Missed_Detection"])

        if total_facings > 0:

            row["Overall_Accuracy"] = round(
                ((total_facings - total_error) / total_facings) * 100,
                2
            )

            row["SKU_Accuracy"] = round(
                (1-(adjusted_error / total_facings)) * 100,
                2
            )


        else:

            row["Overall_Accuracy"] = 0
            row["SKU_Accuracy"] = 0

        result.append(row)

    return result


def get_client_rows(client=None, from_date=None, to_date=None):

    conn = get_connection()

    query = """
        SELECT rd.*
        FROM Report_Data rd
        INNER JOIN Files f
            ON rd.File_ID = f.File_ID
        WHERE 1=1
    """
    print(client,from_date,to_date)
    params = []

    if client and client != "All":
        query += " AND f.Client=?"
        params.append(client)

    if from_date:
        query += " AND f.Report_Date>=?"
        params.append(from_date)

    if to_date:
        query += " AND f.Report_Date<=?"
        params.append(to_date)

    rows = conn.execute(query, params).fetchall()

    conn.close()

    return [dict(row) for row in rows]

if __name__ == "__main__":
    create_tables()