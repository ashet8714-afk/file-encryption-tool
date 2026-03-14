"""
Shared encryption/decryption engine for both desktop and web applications.
Supports all file types (text, images, PDFs, videos, etc.)
"""
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


def get_fernet(key_number: int):
    """
    Derive a valid Fernet key from a numeric key using PBKDF2.
    Works for any file type (text, image, PDF, video).
    """
    password = str(key_number).encode()
    # Fixed salt ensures same key is derived each time
    salt = b'\x00'*16
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100_000,
        backend=default_backend()
    )
    key = base64.urlsafe_b64encode(kdf.derive(password))
    return Fernet(key)


def encrypt_file(file_path, key_number):
    """
    Encrypt any file type (text, binary, images, PDFs, videos, etc.)
    Preserves the original file extension.
    Returns: (success: bool, message: str)
    """
    try:
        fernet = get_fernet(key_number)
        with open(file_path, "rb") as f:
            data = f.read()
        if not data:
            return False, "File is empty."
        encrypted = fernet.encrypt(data)

        # Preserve original extension: file.pdf -> file_encrypted.pdf
        base_name, ext = os.path.splitext(file_path)
        out_file = base_name + "_encrypted" + ext
        with open(out_file, "wb") as f:
            f.write(encrypted)
        return True, f"File encrypted successfully: {out_file}"
    except Exception as e:
        return False, f"Error: {str(e)}"


def decrypt_file(file_path, key_number):
    """
    Decrypt any file type (text, binary, images, PDFs, videos, etc.)
    Restores the original file extension.
    Returns: (success: bool, message: str)
    """
    try:
        fernet = get_fernet(key_number)
        with open(file_path, "rb") as f:
            data = f.read()
        if not data:
            return False, "File is empty."
        decrypted = fernet.decrypt(data)

        # Restore original extension: file_encrypted.pdf -> file_decrypted.pdf
        base_name, ext = os.path.splitext(file_path)
        if base_name.endswith("_encrypted"):
            base_name = base_name[:-10]  # Remove "_encrypted" suffix
        out_file = base_name + "_decrypted" + ext

        with open(out_file, "wb") as f:
            f.write(decrypted)
        return True, f"File decrypted successfully: {out_file}"
    except Exception as e:
        return False, f"Error: {str(e)}"
