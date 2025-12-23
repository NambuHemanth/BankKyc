import os, hashlib
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

STORAGE_DIR = "storage"

def _derive_key():
    key = hashlib.sha256(os.environ.get("STORAGE_KEY", "change_me").encode()).digest()
    return key

def encrypt_bytes(data: bytes) -> bytes:
    key = _derive_key()
    nonce = get_random_bytes(12)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(data)
    return nonce + tag + ciphertext

def store_file(user_id: int, filename: str, data: bytes) -> tuple[str, str]:
    os.makedirs(STORAGE_DIR, exist_ok=True)
    enc = encrypt_bytes(data)
    file_hash = hashlib.sha256(data).hexdigest()
    path = os.path.join(STORAGE_DIR, f"user_{user_id}_{file_hash}_{filename}")
    with open(path, "wb") as f:
        f.write(enc)
    return path, file_hash

# kyc_app/storage.py
def decrypt_bytes(enc: bytes) -> bytes:
    key = _derive_key()
    nonce, tag, ciphertext = enc[:12], enc[12:28], enc[28:]
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    data = cipher.decrypt_and_verify(ciphertext, tag)
    return data

def load_file(path: str) -> bytes:
    with open(path, "rb") as f:
        enc = f.read()
    return decrypt_bytes(enc)

