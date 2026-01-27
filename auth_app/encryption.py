from cryptography.fernet import Fernet
from django.conf import settings
import base64
import hashlib

def get_cipher():
    """Get Fernet cipher using Django secret key"""
    # Use Django's secret key to derive a Fernet key
    # Fernet requires a 32-byte base64-encoded key
    secret = settings.SECRET_KEY.encode()
    # Hash the secret key to get a consistent 32-byte key
    key = base64.urlsafe_b64encode(hashlib.sha256(secret).digest())
    return Fernet(key)

def encrypt_token(token_data):
    """
    Encrypt token data using Fernet encryption with URL-safe encoding
    
    Args:
        token_data (str): The data to encrypt
        
    Returns:
        str: Encrypted token as URL-safe string
    """
    cipher = get_cipher()
    encrypted = cipher.encrypt(token_data.encode())
    # Return as URL-safe base64 string
    # This avoids issues with +/= characters in URLs
    return base64.urlsafe_b64encode(encrypted).decode().rstrip('=')

def decrypt_token(encrypted_token):
    """
    Decrypt token data using Fernet decryption from URL-safe encoding
    
    Args:
        encrypted_token (str): The encrypted token (URL-safe format)
        
    Returns:
        str: Decrypted token data
        
    Raises:
        ValueError: If token is invalid or corrupted
    """
    try:
        cipher = get_cipher()
        # Add padding if needed
        padding = 4 - (len(encrypted_token) % 4)
        if padding != 4:
            encrypted_token = encrypted_token + ('=' * padding)
        
        encrypted_bytes = base64.urlsafe_b64decode(encrypted_token)
        decrypted = cipher.decrypt(encrypted_bytes)
        return decrypted.decode()
    except Exception as e:
        raise ValueError(f"Failed to decrypt token: {str(e)}")
