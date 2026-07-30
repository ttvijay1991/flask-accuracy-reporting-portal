import pandas as pd

from database import get_connection


def generate_report_summary(file_id):

    conn = get_connection()

    df = pd.read_sql(
        """
        SELECT *
        FROM Report_Data
        WHERE File_ID=?
        """,
        conn,
        params=[file_id]
    )

    file_info = pd.read_sql(
        """
        SELECT File_ID,
               Client,
               Report_Date
        FROM Files
        WHERE File_ID=?
        """,
        conn,
        params=[file_id]
    )
    print(df.columns)
    print(df.head)
    client = file_info.loc[0, "Client"]
    report_date = file_info.loc[0, "Report_Date"]

    total_scenes = df["ID"].nunique()

    total_facings = len(df)

    total_error = (df["Recognition_Status"] == 0).sum()
    print(total_error)

    overall_accuracy = round(
        (total_error / total_facings) * 100,
        2
    )

    total_self_issue_scenes = (
        df[df["Comments"].fillna("").str.contains("self", case=False)]["ID"].nunique()
    )
    print(f"total issue scene={total_self_issue_scenes}")

    total_self_issue_facings = (
        df["Comments"]
        .fillna("")
        .str.contains("Shelf", case=False)
        .sum()
    )
    print(f"total_self_issue_facings={total_self_issue_facings}")
    prod_gone_to_empty = (
        df["Comments"]
        .fillna("")
        .str.contains("Empty", case=False)
        .sum()
    )
    print(f"prodgoneempty={prod_gone_to_empty}")
    extra_detection = (
        df["Comments"]
        .fillna("")
        .str.contains("Extra", case=False)
        .sum()
    )
    print(f"extradetection={extra_detection}")

    sku_missed_detection = (
        df["Comments"]
        .fillna("")
        .str.contains("sku", case=False)
        .sum()
    )
    print(sku_missed_detection.dtype)

    if total_scenes > 0:

        shelf_issue_percentage = round(
            (total_self_issue_scenes / total_scenes) * 100,
            1
        )

    else:

        shelf_issue_percentage = 0

    if total_facings > 0:

        shelf_facing_percentage = round(
            (total_self_issue_facings / total_facings) * 100,
            1
        )

        empty_percentage = round(
            (prod_gone_to_empty / total_facings) * 100,
            1
        )

        extra_percentage = round(
            (extra_detection / total_facings) * 100,
            1
        )

        sku_missed_percentage = round(
            (sku_missed_detection / total_facings) * 100,
            1
        )

    else:

        shelf_facing_percentage = 0

        empty_percentage = 0

        extra_percentage = 0

        sku_missed_percentage = 0


    adjusted_error = (total_error - total_self_issue_facings - extra_detection - sku_missed_detection )

    if adjusted_error < 0:
        adjusted_error = 0

    if total_facings > 0:

        adjusted_accuracy = round(

            (
                    (total_facings - adjusted_error)/
                    total_facings
            ) * 100,

            2

        )

    else:

        adjusted_accuracy = 0

    cursor = conn.cursor()

    cursor.execute("""

        INSERT INTO Report_Summary(

        File_ID,
        Client,
        Report_Date,
    
        Total_Scenes,
        Total_Facings,
        Total_Error,
        Overall_Accuracy,
    
        Total_Self_Issue_Scenes,
        Total_Self_Issue_Facings,
    
        Prod_Gone_To_Empty,
        Extra_Detection,
        SKU_Missed_Detection,
    
        Shelf_Issue_Percentage,
        Shelf_Facing_Percentage,
        Empty_Percentage,
        Extra_Percentage,
        SKU_Missed_Percentage,
    
        Adjusted_Error,
        Adjusted_Accuracy
    
        )
    
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    
        """,

        (

                       int(file_id),
                       client,
                       report_date,

                       int(total_scenes),
                       int(total_facings),
                       int(total_error),
                       float(overall_accuracy),

                       int(total_self_issue_scenes),
                       int(total_self_issue_facings),

                       int(prod_gone_to_empty),
                       int(extra_detection),
                       int(sku_missed_detection),

                       float(shelf_issue_percentage),
                       float(shelf_facing_percentage),
                       float(empty_percentage),
                       float(extra_percentage),
                       float(sku_missed_percentage),

                       int(adjusted_error),
                       float(adjusted_accuracy)

        ))

    conn.commit()
    conn.close()