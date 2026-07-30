from database import create_tables, get_connection, get_clients, get_dashboard, get_recent_reports, get_report_details, \
    get_client_summary
from export import export_report_excel
from importer import import_files
from flask import render_template, request, Flask, send_file

# from report import get_report, calculate_summary
print("Creating Database...")

create_tables()


print("Done")

import_files()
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

    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")

    reports = get_client_summary(from_date, to_date)

    return render_template(
        "client_summary.html",
        reports=reports
    )
    )
if __name__ == "__main__":
    app.run(debug=True)

