from Crypto.Cipher import ChaCha20
from Crypto.Random import get_random_bytes
import base64

class FileCrypto:

    
    def __init__(self, key=None):

        self.key = key if key else get_random_bytes(32)
    
    def encrypt_file(self, file_data: bytes) -> bytes:

        # Generate random nonce (8 bytes untuk ChaCha20)
        nonce = get_random_bytes(8)
        
        # Create cipher
        cipher = ChaCha20.new(key=self.key, nonce=nonce)
        
        # Encrypt
        ciphertext = cipher.encrypt(file_data)
        
        # Gabungkan nonce + ciphertext
        return nonce + ciphertext
    
    def decrypt_file(self, encrypted_data: bytes) -> bytes:

        # Extract nonce (8 bytes pertama)
        nonce = encrypted_data[:8]
        ciphertext = encrypted_data[8:]
        
        # Create cipher dengan nonce yang sama
        cipher = ChaCha20.new(key=self.key, nonce=nonce)
        
        # Decrypt
        plaintext = cipher.decrypt(ciphertext)
        
        return plaintext
    
    def get_key_base64(self) -> str:
        return base64.b64encode(self.key).decode('utf-8')
    
    @staticmethod
    def from_key_base64(key_base64: str):
        key = base64.b64decode(key_base64)
        return FileCrypto(key)
    
    @staticmethod
    def get_algorithm_info():
        return {
            "name": "ChaCha20",
            "type": "Stream Cipher",
            "key_size": "256 bits",
            "nonce_size": "64 bits",
            "description": "Modern stream cipher yang cepat dan aman",
            "advantages": [
                "Lebih cepat dari AES tanpa hardware acceleration",
                "Digunakan oleh TLS 1.3, Google Chrome",
                "Resisten terhadap timing attacks",
                "Cocok untuk enkripsi file besar"
            ],
            "usage": "Digunakan untuk enkripsi file (PDF, DOCX, ZIP, dll)"
        }


class HybridFileCrypto:

    pass  