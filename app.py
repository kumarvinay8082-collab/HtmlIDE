import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path

st.set_page_config(layout="wide")

html_file = Path(__file__).parent / "index.html"
html_code = html_file.read_text(encoding="utf-8")

components.html(
    html_code,
    height=850,
    scrolling=True
)