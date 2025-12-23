import requests

def analyze_text(text: str) -> str:
    """
    Generic KYC document analyzer.
    Detects type automatically and extracts key identity fields.
    """
    prompt = (
        "You are a compliance assistant. The text below comes from an identity document. "
        "Step 1: Identify the document type (Aadhaar, PAN, Passport, Driving License, Voter ID, etc.). "
        "Step 2: Extract only the key identity fields: "
        "- Name\n- Date of Birth\n- Gender (if present)\n- Document Number\n- Issuing Authority (if present)\n"
        "Step 3: Mask the document number (show only last 4 digits). "
        "Ignore addresses, phone numbers, or irrelevant text.\n\n"
        f"Text:\n{text}"
    )

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "phi", "prompt": prompt}
        )

        output = ""
        for line in response.iter_lines():
            if line:
                data = line.decode("utf-8")
                if '"response"' in data:
                    output += data.split('"response":"')[1].split('"')[0]

        return f"AI Compliance Summary\n{output.strip()}"

    except Exception as e:
        return f"Ollama error: {e}"


def choose_backend():
    return os.getenv("LLM_BACKEND", "ollama").lower()

