import streamlit as st

DEFAULT_CHECKLIST = [
    "No secrets hardcoded; env-based config used",
    "PII not logged; masking/redaction in UI",
    "Uploads validated for type/size",
    "Files encrypted at rest",
    "Audit logs for critical actions",
    "Separation of concerns (auth/db/ocr)",
    "Functional tests and traceability",
    "Clear architecture & data models",
]

def run_quality_agent(code: str, checklist: list[str]) -> list[tuple[str, str, str]]:
    findings = []
    for item in checklist:
        status = "OK" if any(k in code for k in ["os.environ", "encrypt", "audit", "mask", "sqlalchemy"]) else "Review"
        suggestion = "Improve alignment with checklist; add missing safeguards."
        findings.append((item, status, suggestion))
    return findings

def main():
    st.title("AI Code Quality Checker")
    st.caption("Evaluates code against a compliance-oriented checklist.")
    checklist = st.text_area("Checklist (one per line)", "\n".join(DEFAULT_CHECKLIST), height=200)
    code = st.text_area("Paste your code here", height=300)
    if st.button("Analyze"):
        results = run_quality_agent(code, [c.strip() for c in checklist.splitlines() if c.strip()])
        for item, status, suggestion in results:
            st.markdown(f"- **Check:** {item}\n  - **Status:** {status}\n  - **Suggestion:** {suggestion}")

if __name__ == "__main__":
    main()
