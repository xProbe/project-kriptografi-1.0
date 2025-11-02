from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import base64

class SuperEncryption:

    
    def __init__(self, aes_key=None, caesar_shift=3):
 
        self.aes_key = aes_key if aes_key else get_random_bytes(32)  # 256 bits
        self.caesar_shift = caesar_shift
    
    # ===== CAESAR CIPHER (Klasik) =====
    def caesar_encrypt(self, text: str) -> str:
        result = ""
        for char in text:
            if char.isalpha():
                ascii_offset = 65 if char.isupper() else 97
                shifted = (ord(char) - ascii_offset + self.caesar_shift) % 26
                result += chr(shifted + ascii_offset)
            else:
                result += char
        return result
    
    def caesar_decrypt(self, text: str) -> str:
        result = ""
        for char in text:
            if char.isalpha():
                ascii_offset = 65 if char.isupper() else 97
                shifted = (ord(char) - ascii_offset - self.caesar_shift) % 26
                result += chr(shifted + ascii_offset)
            else:
                result += char
        return result
    
    # ===== AES-256 (Modern) =====
    def aes_encrypt(self, plaintext: str) -> tuple:
   
        cipher = AES.new(self.aes_key, AES.MODE_CBC)
        ct_bytes = cipher.encrypt(pad(plaintext.encode('utf-8'), AES.block_size))
        return ct_bytes, cipher.iv
    
    def aes_decrypt(self, ciphertext: bytes, iv: bytes) -> str:
        cipher = AES.new(self.aes_key, AES.MODE_CBC, iv)
        pt = unpad(cipher.decrypt(ciphertext), AES.block_size)
        return pt.decode('utf-8')
    
    # ===== SUPER ENCRYPTION =====
    def encrypt(self, plaintext: str) -> str:

        # Step 1: Caesar Cipher
        caesar_encrypted = self.caesar_encrypt(plaintext)
        
        # Step 2: AES-256
        ciphertext, iv = self.aes_encrypt(caesar_encrypted)
        
        # Combine IV dan ciphertext, lalu encode ke base64
        combined = iv + ciphertext
        return base64.b64encode(combined).decode('utf-8')
    
    def decrypt(self, encrypted_data: str) -> str:

        # Decode dari base64
        combined = base64.b64decode(encrypted_data)
        
        # Extract IV (16 bytes pertama) dan ciphertext
        iv = combined[:16]
        ciphertext = combined[16:]
        
        # Step 1: AES-256 Decrypt
        caesar_encrypted = self.aes_decrypt(ciphertext, iv)
        
        # Step 2: Caesar Decrypt
        plaintext = self.caesar_decrypt(caesar_encrypted)
        
        return plaintext
    
    def get_key_base64(self) -> str:
        return base64.b64encode(self.aes_key).decode('utf-8')
    
    @staticmethod
    def from_key_base64(key_base64: str, caesar_shift=3):
        aes_key = base64.b64decode(key_base64)
        return SuperEncryption(aes_key, caesar_shift)
    
    @staticmethod
    def get_algorithm_info():
        return {
            "name": "Super Encryption",
            "modern_algorithm": "AES-256 CBC",
            "classic_algorithm": "Caesar Cipher",
            "description": "Kombinasi enkripsi klasik dan modern untuk keamanan berlapis",
            "encryption_flow": "Plaintext → Caesar → AES-256 → Ciphertext",
            "decryption_flow": "Ciphertext → AES-256 → Caesar → Plaintext"
        }