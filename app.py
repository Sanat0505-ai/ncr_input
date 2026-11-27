import os
from datetime import date, datetime
import streamlit as st
import psycopg2

st.set_page_config(page_title="Digital NCR Entry", page_icon="📝", layout="wide")
st.title("Digital NCR Management")
st.caption("Create and submit construction Non-Conformance Reports")

def db_url():
    try:
        return st.secrets["DATABASE_URL"]
    except Exception:
        return os.getenv("DATABASE_URL", "")

def connect():
    url = db_url()
    if not url:
        raise RuntimeError("DATABASE_URL is not configured. Add it under Streamlit app Secrets.")
    return psycopg2.connect(url, sslmode="require", connect_timeout=15)

def suggested_number():
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""SELECT MAX(ncr_no) FROM ncr_records
                           WHERE ncr_no ~ '^[0-9]+$'""")
            value = cur.fetchone()[0]
    return str(int(value) + 1).zfill(max(10, len(value))) if value else "0000000001"

try:
    ncr_suggestion = suggested_number()
    st.success("Connected to Neon PostgreSQL")
except Exception as exc:
    ncr_suggestion = ""
    st.warning(f"Database connection: {exc}")

with st.expander("Database configuration", expanded=not bool(db_url())):
    st.write("Add your Neon connection string in Streamlit Secrets:")
    st.code('DATABASE_URL = "postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require"', language="toml")
    st.caption("Never publish your database password in GitHub or in app.py.")

st.divider()
with st.form("ncr_form"):
    st.subheader("1. Basic information")
    a,b,c = st.columns(3)
    with a:
        ncr_no = st.text_input("NCR No. *", value=ncr_suggestion)
        activity = st.text_input("Activity *")
        division = st.text_input("Division", value="T&D")
        project_name = st.text_input("Project Name *")
        location = st.text_input("Location *")
    with b:
        ncr_date = st.date_input("NCR Date", value=date.today())
        record_date = st.text_input("Date / Created At", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        close_date = st.text_input("Close Date (optional)", placeholder="YYYY-MM-DD HH:MM:SS")
        no_of_days = st.number_input("No. of Days", min_value=0, value=0, step=1)
    with c:
        user_name = st.text_input("User Name")
        issued_to = st.text_input("Issued To")
        status = st.selectbox("Status", ["Open", "Partially Closed", "Close", "Rejected"])
        identified_by = st.selectbox("Identified By", ["Internal", "External", "Customer", "Other"])

    st.subheader("2. Construction details")
    a,b,c = st.columns(3)
    with a:
        sub_activity = st.text_input("Sub Activity")
        contractor_name = st.text_input("Contractor Name")
    with b:
        non_conformance_category = st.text_input("Non Conformance Category")
        severity = st.selectbox("Severity", ["Observation", "Minor", "Major", "Critical"])
    with c:
        proposed_remedial = st.text_input("Proposed Remedial")
        identified = st.text_input("Identified")

    st.subheader("3. Non-conformance and corrective action")
    non_conformance_details = st.text_area("Non Conformance Details *")
    proposed_correction = st.text_area("Proposed Correction")
    corrective_action = st.text_area("Corrective Action")
    root_cause = st.text_area("Root Cause")

    st.subheader("4. Cost and quantity information")
    a,b,c = st.columns(3)
    with a:
        man_days = st.number_input("Man Days", min_value=0.0, value=0.0, step=0.5)
        root_cause_category = st.text_input("Root Cause Category")
    with b:
        cost_of_quality = st.number_input("Cost Of Quality", min_value=0.0, value=0.0, step=1.0)
        mark_no = st.text_input("Mark No.")
    with c:
        bundle_no = st.text_input("Bundle No.")
        quantity = st.text_input("Quantity", help="Kept as text to preserve blank/source values.")
    a,b = st.columns(2)
    with a:
        total_affected_bundle = st.text_input("Total Affected Bundle")
    with b:
        penalty_amount = st.text_input("Penalty Amount")
    show_record = st.checkbox("Show this record", value=True)

    submitted = st.form_submit_button("Submit NCR", type="primary", use_container_width=True)

if submitted:
    required = {
        "NCR No.": ncr_no, "Activity": activity, "Project Name": project_name,
        "Location": location, "Non Conformance Details": non_conformance_details
    }
    missing = [key for key,val in required.items() if not val.strip()]
    if missing:
        st.error("Please complete: " + ", ".join(missing))
    else:
        try:
            created = datetime.strptime(record_date.strip(), "%Y-%m-%d %H:%M:%S")
            closed = datetime.strptime(close_date.strip(), "%Y-%m-%d %H:%M:%S") if close_date.strip() else None
            vals = (
                ncr_no.strip(), activity, division, project_name, location, ncr_date,
                closed, created, int(no_of_days), user_name, issued_to, status,
                sub_activity, contractor_name, identified_by, non_conformance_category,
                proposed_remedial, severity, identified, non_conformance_details,
                proposed_correction, corrective_action, root_cause, man_days,
                root_cause_category, cost_of_quality, mark_no, bundle_no, quantity,
                total_affected_bundle, penalty_amount, show_record
            )
            cols = """ncr_no, activity, division, project_name, location, ncr_date,
            close_date, record_date, no_of_days, user_name, issued_to, status,
            sub_activity, contractor_name, identified_by, non_conformance_category,
            proposed_remedial, severity, identified, non_conformance_details,
            proposed_correction, corrective_action, root_cause, man_days,
            root_cause_category, cost_of_quality, mark_no, bundle_no, quantity,
            total_affected_bundle, penalty_amount, show_record"""
            with connect() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        f"INSERT INTO ncr_records ({cols}) VALUES ({','.join(['%s']*32)})",
                        vals
                    )
            st.success(f"NCR {ncr_no} saved successfully in Neon PostgreSQL.")
        except ValueError as exc:
            st.error(f"Invalid date/time. Use YYYY-MM-DD HH:MM:SS. Details: {exc}")
        except Exception as exc:
            st.error(f"Could not save NCR: {exc}")
            st.info("Confirm that ncr_records exists and has the 32 expected columns.")

st.divider()
st.caption("Prototype application. Use dummy data for testing and obtain company approval before entering confidential company records.")
