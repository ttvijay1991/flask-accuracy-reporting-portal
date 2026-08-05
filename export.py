from io import BytesIO

import pandas as pd

from openpyxl import Workbook
from openpyxl.styles import (Font,PatternFill, Border,Side,Alignment)

from database import get_connection, get_client_rows, get_clientdashboard

header_fill = PatternFill(fill_type="solid", fgColor="1F4E78")
header_font = Font(bold=True, color="000000")
# Light Blue
sub_fill = PatternFill(fill_type="solid",fgColor="D9EAF7")

# White Font
white_font = Font( bold=True,color="FFFFFF",size=12)

# Bold Font
bold_font = Font(bold=True)

# Center Alignment
center = Alignment(horizontal="center",vertical="center")

# Thin Border
thin = Side(border_style="thin",color="000000")

border = Border(left=thin,right=thin,top=thin,bottom=thin)



def export_report_excel(report_id):
    print("Report ID :", report_id)
    conn = get_connection()

    # Get Summary
    summary = conn.execute(
        """
        SELECT *
        FROM Report_Summary
        WHERE Report_ID=?
        """,
        (report_id,)
    ).fetchone()

    if summary is None:
        conn.close()
        return None

    summary = dict(summary)
    print("Summary :", summary)

    file_id = summary["File_ID"]

    # Get Detail
    detail_df = pd.read_sql(
        """
        SELECT *
        FROM Report_Data
        WHERE File_ID=?
        """,
        conn,
        params=(file_id,)
    )

    conn.close()

    wb = Workbook()
    # ===========================
    # Summary Sheet
    # ===========================

    ws = wb.active
    ws.title = "Summary"


    ws = wb["Summary"]

    # Header
    ws.merge_cells("A2:B2")
    ws["A2"] = "Client"
    ws["A3"] = summary["Client"]
    ws.merge_cells("C2:D2")
    ws["C2"] = "Report_Date"
    ws["C3"] = summary["Report_Date"]

    # Overall Summary
    ws["A5"] = "Total_Scenes"
    ws["A5"] = "Total_Scenes"
    ws["B5"] = "Total_Facings"
    ws["C5"] = "Total_Error"
    ws["D5"] = "Overall_Accuracy"
    ws["A6"] = summary["Total_Scenes"]
    ws["B6"] = summary["Total_Facings"]
    ws["C6"] = summary["Total_Error"]
    ws["D6"] = summary["Overall_Accuracy"]

    # Shelf Issue
    ws["A7"] = "Total_Scenes"
    ws["B7"] = "Total_Self_Issue_Scenes"
    ws["C7"] = "Shelf_Issue_Percentage"
    ws["A8"] = summary["Total_Scenes"]
    ws["B8"] = summary["Total_Self_Issue_Scenes"]
    ws["C8"] = summary["Shelf_Issue_Percentage"]

    # Shelf Facing
    ws["A9"] = "Total_Facings"
    ws["B9"] = "Total_Self_Issue_Facings"
    ws["C9"] = "Shelf_Facing_Percentage"
    ws["A10"] = summary["Total_Facings"]
    ws["B10"] = summary["Total_Self_Issue_Facings"]
    ws["C10"] = summary["Shelf_Facing_Percentage"]

    # Product Gone Empty
    ws["A11"] = "Total_Facings"
    ws["B11"] = "Prod_Gone_To_Empty"
    ws["C11"] = "Empty_Percentage"
    ws["A12"] = summary["Total_Facings"]
    ws["B12"] = summary["Prod_Gone_To_Empty"]
    ws["C12"] = summary["Empty_Percentage"]

    # Extra Detection
    ws["A13"] = "Total_Facings"
    ws["B13"] = "Extra_Detection"
    ws["C13"] = "Extra_Percentage"
    ws["A14"] = summary["Total_Facings"]
    ws["B14"] = summary["Extra_Detection"]
    ws["C14"] = summary["Extra_Percentage"]

    # SKU Missed Detection
    ws["A15"] = "Total_Facings"
    ws["B15"] = "SKU_Missed_Detection"
    ws["C15"] = "SKU_Missed_Percentage"
    ws["A16"] = summary["Total_Facings"]
    ws["B16"] = summary["SKU_Missed_Detection"]
    ws["C16"] = summary["SKU_Missed_Percentage"]

    # Adjusted Accuracy
    ws["A17"] = "Total_Facings"
    ws["B17"] = "Adjusted_Error"
    ws["C17"] = "Adjusted_Accuracy"
    ws["A18"] = summary["Total_Facings"]
    ws["B18"] = summary["Adjusted_Error"]
    ws["C18"] = summary["Adjusted_Accuracy"]
    # ===========================
    # Detail Sheet
    # ===========================
    ws.merge_cells("A1:D1")

    cell = ws["A1"]

    cell.value = "SKU ACCURACY REPORT"

    cell.fill = header_fill
    cell.font = white_font
    cell.alignment = center
    cell.border = border
    max_row = ws.max_row
    max_col = ws.max_column

    # formating header
    for col in range(1, max_col + 1):
        cell = ws.cell(row=1, column=col)
        cell.font = header_font
        cell.alignment = center
        cell.border = border
    for cell in ["A2","C2"] :
         ws[cell].border = border




    detail_ws = wb.create_sheet("Detail")
    detail_ws.delete_rows(2, detail_ws.max_row)

    detail_ws.append(list(detail_df.columns))

    for row in detail_df.itertuples(index=False):
        detail_ws.append(list(row))

    # ===========================
    # Return Excel
    # ===========================

    output = BytesIO()

    wb.save(output)

    output.seek(0)

    return output

def export_client_summary_excel(client=None, from_date=None, to_date=None):

    summary = get_clientdashboard(client, from_date, to_date)

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        # Summary Sheet
        summary_df = pd.DataFrame(summary)

        if summary_df.empty:

            summary_df = pd.DataFrame(columns=[
                "Client",
                "Total_Scenes",
                "Total_Facings",
                "Total_Error",
                "Overall_Accuracy",
                "SKU_Accuracy",
                "Total_Self_Issue_Scenes",
                "Total_Self_Issue_Facings",
                "Prod_Gone_To_Empty",
                "Extra_Detection",
                "SKU_Missed_Detection"
            ])

        summary_df.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        # Client Sheets
        for item in summary:

            client_name = item["Client"]

            rows = get_client_rows(
                client_name,
                from_date,
                to_date
            )

            df = pd.DataFrame(rows)

            if df.empty:
                continue

            df.to_excel(
                writer,
                sheet_name=client_name[:31],
                index=False
            )

    output.seek(0)

    return output