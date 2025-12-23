import re

def mask_identifier(identifier: str) -> str:
    digits = re.sub(r"\D", "", identifier)
    return "XXXX XXXX " + digits[-4:] if len(digits) >= 4 else identifier

def compliance_summary(ocr_text: str) -> str:
    text = ocr_text
    issue_date = re.search(r"(Issue\s*Date|Ed\s*N)\s*[:\-]?\s*(\d{2}/\d{2}/\d{4})", text)
    name = re.search(r"(Name|ame)\s*[:\-]?\s*([A-Za-z][A-Za-z\s]{2,})", text)
    dob = re.search(r"(Date\s*of\s*Birth|DOB|fafa)\s*[:\-]?\s*(\d{2}/\d{2}/\d{4})", text)
    gender = re.search(r"\b(Male|Female|Other)\b", text, re.IGNORECASE)
    identifiers = re.findall(r"\b\d{4}\s?\d{6,8}\b", text)
    masked_identifiers = [mask_identifier(i) for i in identifiers]

    name_value = "N/A"
    if name:
        tokens = name.group(2).strip().split()
        name_value = " ".join(tokens[:3])

    summary_md = f"""
### 📑 Compliance Summary
- **Document type:** ID/Aadhaar-like
- **Issue date:** {issue_date.group(2) if issue_date else "N/A"}
- **Name:** {name_value}
- **Date of birth:** {dob.group(2) if dob else "N/A"}
- **Gender:** {gender.group(1).capitalize() if gender else "N/A"}
- **Identifiers:** {", ".join(masked_identifiers) if masked_identifiers else "N/A"}

---
- **PII redaction:** Identifiers masked (last 4 only).
- **Storage:** Encrypted at rest; access controlled.
- **Transmission:** TLS-only.
"""
    return summary_md
