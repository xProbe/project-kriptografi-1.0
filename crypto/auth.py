import bcrypt

class AuthManager:

    @staticmethod
    def hash_password(password: str) -> str:

        # Generate salt dan hash password
        salt = bcrypt.gensalt(rounds=12)  # rounds=12 untuk keseimbangan security dan performa
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:

        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                hashed_password.encode('utf-8')
            )
        except Exception:
            return False
    
    @staticmethod
    def get_hash_info():

        return {
            "algorithm": "bcrypt",
            "description": "Adaptive hash function designed for passwords",
            "rounds": 12,
            "features": [
                "Automatic salt generation",
                "Slow hashing (brute force resistant)",
                "Adaptive cost factor",
                "Industry standard for password storage"
            ]
        }