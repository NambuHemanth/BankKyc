import os
import streamlit as st
from kyc_app.db import init_db, get_session
from kyc_app.models import User, Document, KycStatus, AuditLog, ValidDocument
from kyc_app.storage import store_file
from kyc_app.ocr import ocr_image, ocr_pdf, clean_ocr_text
from kyc_app.compliance import compliance_summary
from kyc_app.ai import analyze_text, choose_backend
from kyc_app.security import require_login, mask_for_ui
import hashlib
from kyc_app.db import get_session
from kyc_app.models import User
from kyc_app.auth import create_jwt, verify_jwt, get_current_user_id

st.set_page_config(page_title="Secure Banking KYC", layout="centered")
init_db()


def register_view():
    st.header("Register")
    # Unique keys for registration widgets
    name = st.text_input("Full Name", key="register_name")
    email = st.text_input("Email", key="register_email")
    password = st.text_input("Password", type="password", key="register_password")
    if st.button("Register", key="register_button"):
        if not name or not email or not password:
            st.error("All fields are required.")
            return

        s = get_session()
        try:
            existing = s.query(User).filter(User.email == email).first()
            if existing:
                st.error("Email already registered. Please log in.")
                return

            password_hash = hashlib.sha256(password.encode()).hexdigest()
            new_user = User(name=name, email=email, password_hash=password_hash)
            s.add(new_user)
            s.commit()
            st.success("Registration successful! You can now log in.")
        finally:
            s.close()


def login_view():
    st.header("Login")
    # Unique keys for login widgets
    email = st.text_input("Email", key="login_email")
    password = st.text_input("Password", type="password", key="login_password")
    if st.button("Login", key="login_button"):
        s = get_session()
        try:
            user = s.query(User).filter(User.email == email).first()
            if user and user.password_hash == hashlib.sha256(password.encode()).hexdigest():
                token = create_jwt(user.id)
                st.session_state.jwt_token = token
                st.success("Logged in with JWT.")

            else:
                st.error("Invalid credentials.")
        finally:
            s.close()


def upload_view():
    # Require a valid JWT
    user_id = get_current_user_id()
    if not user_id:
        st.error("Please log in first.")
        return

    st.header("Upload KYC Documents")
    doc_types = {
        "id_proof": "ID Proof",
        "address_proof": "Address Proof",
        "photo": "Photo",
    }

    s = get_session()
    try:
        for key, label in doc_types.items():
            st.subheader(label)
            file = st.file_uploader(
                f"Upload {label}",
                type=["pdf", "png", "jpg", "jpeg"],
                key=f"upl_{key}"
            )
            if file is not None:
                data = file.read()
                path, file_hash = store_file(user_id, file.name, data)

                doc = Document(
                    user_id=user_id,
                    doc_type=key,
                    filename=file.name,
                    storage_path=path,
                    mime_type=file.type,
                    size=len(data),
                    file_hash=file_hash,
                    status="uploaded",
                )
                s.add(doc)

                s.add(AuditLog(
                    user_id=user_id,
                    action="upload",
                    entity_type="Document",
                    entity_id=0,
                    meta_info=f"{key}:{file.name}"
                ))

                s.commit()
                st.success(f"{label} uploaded securely.")
    finally:
        s.close()

def get_current_user_id():
    token = st.session_state.get("jwt_token")
    if not token:
        return None
    return verify_jwt(token)


def analysis_view():
    st.header("AI Analysis")

    # Verify user via JWT
    user_id = get_current_user_id()
    if not user_id:
        st.error("You must be logged in with a valid token.")
        return

    s = get_session()
    try:
        docs = s.query(Document).filter(Document.user_id == user_id).all()
        if not docs:
            st.info("No documents uploaded yet.")
            return

        for d in docs:
            with st.expander(f"Document: {d.filename}", expanded=False):
                # OCR depending on type
                if d.filename.lower().endswith((".jpg", ".jpeg", ".png")):
                    raw_text = ocr_image(d.storage_path)
                elif d.filename.lower().endswith(".pdf"):
                    raw_text = ocr_pdf(d.storage_path)
                else:
                    st.warning("Unsupported file type.")
                    continue

                # Unique key for each text_area
                st.text_area(
                    "Extracted Text",
                    raw_text,
                    height=200,
                    key=f"text_{d.id}"
                )

                # Unique key for each button
                if st.button(f"Run AI analysis on {d.filename}", key=f"analyze_{d.id}"):
                    result = analyze_text(raw_text)
                    st.markdown("### AI Compliance Summary")
                    st.write(result)

    finally:
        s.close()

def dashboard_view():
    require_login()
    st.header("Dashboard")
    s = get_session()
    try:
        docs = s.query(Document).filter(Document.user_id == st.session_state.user_id).all()
        statuses = {d.doc_type: d.status for d in docs}
        st.write("KYC Status per document:", statuses)
        progress = int(100 * sum(1 for v in statuses.values() if v in ("processed", "verified")) / max(len(statuses), 1))
        st.progress(progress)
        if st.button("Export compliance report"):
            # Simple example; implement real CSV generation from DB
            csv = "doc_id,doc_type,status\n" + "\n".join(f"{d.id},{d.doc_type},{d.status}" for d in docs)
            st.download_button("Download CSV", data=csv, file_name="compliance_report.csv", mime="text/csv")
    finally:
        s.close()

st.title("Secure Banking KYC")
tab1, tab2, tab3, tab4 = st.tabs(["Login", "Register", "Upload", "Analysis"])
with tab1: login_view()
with tab2: register_view()
with tab3: upload_view()
with tab4: analysis_view()
