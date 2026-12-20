
import streamlit as st
import streamlit.components.v1 as components
from databricks import sql
from pathlib import Path
import os

# Page configuration
st.set_page_config(
    page_title="My HTML IDE",
    layout="wide"
)

st.title("My HTML IDE")
st.write("Write HTML code, run it and save every execution in Databricks.")

# Databricks configuration
WAREHOUSE_ID = os.getenv("DATABRICKS_WAREHOUSE_ID")

# HTML editor
default_html = """<!DOCTYPE html>
<html>
<head>
    <title>My First Page</title>
</head>
<body>
    <h1>Hello World!</h1>
    <p>Welcome to my HTML IDE.</p>
    <button onclick="alert('Hello!')">Click Me</button>
</body>
</html>
"""

if "html_code" not in st.session_state:
    st.session_state.html_code = default_html

html_code = st.text_area(
    "HTML Code Editor",
    height=350,
    key="html_code"
)

# Run button
if st.button("▶ Run", type="primary"):

    # Show HTML preview
    st.subheader("Live Preview")
    components.html(
        html_code,
        height=500,
        scrolling=True
    )

    try:
        if not WAREHOUSE_ID:
            raise ValueError("SQL Warehouse ID is not configured.")

        # Connect to Databricks SQL Warehouse
        with sql.connect(
            server_hostname=os.environ["DATABRICKS_SERVER_HOSTNAME"],
            http_path=f"/sql/1.0/warehouses/{WAREHOUSE_ID}",
            credentials_provider=lambda: st.context.headers[
                "X-Forwarded-Access-Token"
            ]
        ) as connection:

            with connection.cursor() as cursor:

                cursor.execute("""
                    INSERT INTO
                    html_ide_catalog.html_ide_schema.html_ide_runs
                    (html_code, run_time)
                    VALUES (?, CURRENT_TIMESTAMP())
                """, [html_code])

        st.success("HTML executed and saved in Databricks table!")

    except Exception as e:
        st.error(f"Database save failed: {e}")

# Display saved runs
st.divider()
st.subheader("Previous Executions")

if st.button("Refresh History"):
    try:
        with sql.connect(
            server_hostname=os.environ["DATABRICKS_SERVER_HOSTNAME"],
            http_path=f"/sql/1.0/warehouses/{WAREHOUSE_ID}",
            credentials_provider=lambda: st.context.headers[
                "X-Forwarded-Access-Token"
            ]
        ) as connection:

            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT run_id, run_time, html_code
                    FROM html_ide_catalog.html_ide_schema.html_ide_runs
                    ORDER BY run_id DESC
                    LIMIT 50
                """)

                rows = cursor.fetchall()

        st.dataframe(
            [
                {
                    "Run ID": row[0],
                    "Run Time": row[1],
                    "HTML Code": row[2]
                }
                for row in rows
            ],
            use_container_width=True
        )

    except Exception as e:
        st.error(f"History loading failed: {e}")
