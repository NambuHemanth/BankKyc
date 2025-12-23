import re
import streamlit as st

def require_login():
    if "user_id" not in st.session_state or not st.session_state.user_id:
        st.warning("Please log in first.")
        st.stop()

def mask_for_ui(text: str) -> str:
    # Mask Aadhaar-like numbers in any UI surface
    def repl(m):
        s = m.group(0)
        digits = re.sub(r"\D", "", s)
        return "XXXX XXXX " + digits[-4:]
    return re.sub(r"\b\d{4}\s?\d{6,8}\b", repl, text)
