from openpyxl.styles.builtins import output
from io import BytesIO

import pandas as pd
from database import create_tables, get_connection, get_clients, get_dashboard, get_recent_reports, get_report_details, \
    get_client_summary, get_clientdashboard, get_client_rows
from export import export_report_excel, export_client_summary_excel
from importer import import_files
from flask import render_template, request, Flask, send_file

# from report import get_report, calculate_summary
# print("Creating Database...")
#
# create_tables()
#
#
# print("Done")
#
# import_files()
app = Flask(__name__)
@app.route("/report")
def reports():

    conn = get_connection()

    reports = conn.execute("""
        SELECT *
        FROM Report_Summary
        ORDER BY Report_ID DESC
    """).fetchall()

    conn.close()

    return render_template(
        "report.html",
        reports=reports
    )
@app.route("/", methods=["GET"])
def dashboard():
    client = request.args.get("client")
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    summary = get_dashboard(client, from_date, to_date)
    clients = get_clients()
    reports = get_recent_reports(client, from_date, to_date)
    report_id = request.args.get("report_id")
    selected_report = None

    report_id = request.args.get("report_id")

    selected_report = None

    if report_id:
        selected_report = get_report_details(report_id)

    return render_template(

        "dashboard.html",

        summary=summary,

        clients=clients,

        reports=reports,

        selected_report=selected_report

    )


@app.route("/report/<int:report_id>")
def report_detail(report_id):

    conn = get_connection()

    summary = conn.execute("""
        SELECT *
        FROM Report_Summary
        WHERE Report_ID=?
    """, (report_id,)).fetchone()

    conn.close()

    return render_template(
        "report_details.html",
        summary=summary
    )


@app.route("/export_report/<int:report_id>")
def export_report(report_id):

    excel_file = export_report_excel(report_id)

    if excel_file is None:
        return "Report not found", 404

    return send_file(
        excel_file,
        as_attachment=True,
        download_name=f"Report_{report_id}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

@app.route("/client-summary")
def client_summary():
    client = request.args.get("client")
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")
    clients = get_clients()
    reports = get_clientdashboard(client,from_date, to_date)

    return render_template(
        "client_summary.html",
        reports=reports,

    )
# @app.route("/report/<int:report_id>")
# def report_detail(report_id):
#
#     conn = get_connection()
#
#     summary = conn.execute("""
#         SELECT *
#         FROM Report_Summary
#         WHERE Report_ID=?
#     """, (report_id,)).fetchone()
#
#     conn.close()
#
#     return render_template(
#         "report_details.html",
#         summary=summary
#     )

# @app.route("/export-client-summary")
# def export_client_summary():

    # # Get filters from URL
    # client = request.args.get("client")
    # from_date = request.args.get("from_date")
    # to_date = request.args.get("to_date")
    #
    # # Get summary data
    # summary = get_clientdashboard(client, from_date, to_date)
    #
    # output = BytesIO()
    #
    # with pd.ExcelWriter(output, engine="openpyxl") as writer:
    #
    #     # -----------------------------
    #     # Summary Sheet
    #     # -----------------------------
    #     summary_df = pd.DataFrame(summary)
    #
    #     if summary_df.empty:
    #         summary_df = pd.DataFrame(
    #             columns=[
    #                 "Client",
    #                 "Total_Scenes",
    #                 "Total_Facings",
    #                 "Total_Error",
    #                 "Overall_Accuracy",
    #                 "SKU_Accuracy",
    #                 "Total_Self_Issue_Scenes",
    #                 "Total_Self_Issue_Facings",
    #                 "Prod_Gone_To_Empty",
    #                 "Extra_Detection",
    #                 "SKU_Missed_Detection"
    #             ]
    #         )
    #
    #     summary_df.to_excel(
    #         writer,
    #         sheet_name="Summary",
    #         index=False
    #     )
    #
    #     # -----------------------------
    #     # Client Wise Sheets
    #     # -----------------------------
    #     for item in summary:
    #
    #         client_name = item["Client"]
    #
    #         rows = get_client_rows(
    #             client_name,
    #             from_date,
    #             to_date
    #         )
    #
    #         df = pd.DataFrame(rows)
    #
    #         if df.empty:
    #             continue
    #
    #         sheet_name = client_name[:31]
    #
    #         df.to_excel(
    #             writer,
    #             sheet_name=sheet_name,
    #             index=False
    #         )
    #
    # output.seek(0)
    #
    # return send_file(
    #     output,
    #     download_name="Client_Summary.xlsx",
    #     as_attachment=True,
    #     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    # )

@app.route("/export-client-summary")
def export_client_summary():
    client = request.args.get("client")
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    excel_file = export_client_summary_excel(
         client,
        from_date,
        to_date
    )

    return send_file(
        excel_file,
        as_attachment=True,
        download_name="Client_Summary.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


if __name__ == "__main__":
    app.run(debug=True)

