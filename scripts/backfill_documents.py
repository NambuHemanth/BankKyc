import os
import hashlib
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys, os
# Add the parent directory (KYC_Final) to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from kyc_app.models import Document, Base






# Adjust your DB connection string
DATABASE_URL = "postgresql://user:password@localhost/kyc_db"

engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)

def compute_file_hash(file_path: str) -> str:
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()

def backfill():
    session = Session()
    docs = session.query(Document).all()
    for doc in docs:
        try:
            # Compute file hash if missing
            if not doc.file_hash and os.path.exists(doc.storage_path):
                doc.file_hash = compute_file_hash(doc.storage_path)

            # Populate doc_number if OCR text contains known ID patterns
            if not doc.doc_number and doc.ocr_text:
                # Example regex for Aadhaar/PAN/Passport (simplify as needed)
                import re
                aadhaar_match = re.search(r"\b\d{4}\s\d{4}\s\d{4}\b", doc.ocr_text)
                pan_match = re.search(r"[A-Z]{5}[0-9]{4}[A-Z]{1}", doc.ocr_text)
                passport_match = re.search(r"[A-Z][0-9]{7}", doc.ocr_text)

                if aadhaar_match:
                    doc.doc_number = aadhaar_match.group(0)
                elif pan_match:
                    doc.doc_number = pan_match.group(0)
                elif passport_match:
                    doc.doc_number = passport_match.group(0)

            session.add(doc)
        except Exception as e:
            print(f"Error processing doc {doc.id}: {e}")

    session.commit()
    session.close()

if __name__ == "__main__":
    backfill()
    print("Backfill complete.")
