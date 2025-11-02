import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime

class DatabaseManager:

    
    def __init__(self, host="localhost", user="root", password="", database="crypto_app"):
    #    init awal db
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        
        self.create_database()
        
        self.init_database()
    
    def get_connection(self):
        try:
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None
    
    def create_database(self):
        try:
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            cursor = connection.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            cursor.close()
            connection.close()
            print(f"✓ Database '{self.database}' ready")
        except Error as e:
            print(f"Error creating database: {e}")
    
    def init_database(self):
        conn = self.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        
        try:
            #tabel users
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            #tabel encrypted messages (text/database)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS encrypted_messages (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    message_encrypted TEXT NOT NULL,
                    algorithm VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            #tabel encrypted files
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS encrypted_files (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    filename VARCHAR(255) NOT NULL,
                    file_data LONGBLOB NOT NULL,
                    algorithm VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            #tabel steganography images
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stego_images (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    original_filename VARCHAR(255) NOT NULL,
                    stego_image LONGBLOB NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            conn.commit()
            print("✓ All tables initialized")
            
        except Error as e:
            print(f"Error initializing tables: {e}")
        finally:
            cursor.close()
            conn.close()
    
    # ===== USER OPERATIONS =====
    def create_user(self, username, password_hash):
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, password_hash)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"Error creating user: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    def get_user(self, username):
        conn = self.get_connection()
        if not conn:
            return None
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, username, password_hash FROM users WHERE username = %s",
                (username,)
            )
            user = cursor.fetchone()
            return user
        except Error as e:
            print(f"Error getting user: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    
    # ===== MESSAGE OPERATIONS =====
    def save_encrypted_message(self, user_id, encrypted_message, algorithm):
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO encrypted_messages (user_id, message_encrypted, algorithm) VALUES (%s, %s, %s)",
                (user_id, encrypted_message, algorithm)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"Error saving message: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    def get_user_messages(self, user_id):
        conn = self.get_connection()
        if not conn:
            return []
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, message_encrypted, algorithm, created_at FROM encrypted_messages WHERE user_id = %s ORDER BY created_at DESC",
                (user_id,)
            )
            messages = cursor.fetchall()
            return messages
        except Error as e:
            print(f"Error getting messages: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    
    def delete_message(self, message_id, user_id):
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM encrypted_messages WHERE id = %s AND user_id = %s",
                (message_id, user_id)
            )
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"Error deleting message: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    # ===== FILE OPERATIONS =====
    def save_encrypted_file(self, user_id, filename, file_data, algorithm):
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO encrypted_files (user_id, filename, file_data, algorithm) VALUES (%s, %s, %s, %s)",
                (user_id, filename, file_data, algorithm)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"Error saving file: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    def get_user_files(self, user_id):
        conn = self.get_connection()
        if not conn:
            return []
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, filename, algorithm, created_at FROM encrypted_files WHERE user_id = %s ORDER BY created_at DESC",
                (user_id,)
            )
            files = cursor.fetchall()
            return files
        except Error as e:
            print(f"Error getting files: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    
    def get_file_data(self, file_id):
        conn = self.get_connection()
        if not conn:
            return None
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT filename, file_data FROM encrypted_files WHERE id = %s",
                (file_id,)
            )
            file = cursor.fetchone()
            return file
        except Error as e:
            print(f"Error getting file data: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    
    def delete_file(self, file_id, user_id):
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM encrypted_files WHERE id = %s AND user_id = %s",
                (file_id, user_id)
            )
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"Error deleting file: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    # ===== STEGO IMAGE OPERATIONS =====
    def save_stego_image(self, user_id, filename, image_data):
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO stego_images (user_id, original_filename, stego_image) VALUES (%s, %s, %s)",
                (user_id, filename, image_data)
            )
            conn.commit()
            return True
        except Error as e:
            print(f"Error saving stego image: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    def get_user_stego_images(self, user_id):
        conn = self.get_connection()
        if not conn:
            return []
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, original_filename, created_at FROM stego_images WHERE user_id = %s ORDER BY created_at DESC",
                (user_id,)
            )
            images = cursor.fetchall()
            return images
        except Error as e:
            print(f"Error getting stego images: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    
    def get_stego_image_data(self, image_id):
        conn = self.get_connection()
        if not conn:
            return None
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT original_filename, stego_image FROM stego_images WHERE id = %s",
                (image_id,)
            )
            image = cursor.fetchone()
            return image
        except Error as e:
            print(f"Error getting stego image data: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    
    def delete_stego_image(self, image_id, user_id):
        conn = self.get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM stego_images WHERE id = %s AND user_id = %s",
                (image_id, user_id)
            )
            conn.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"Error deleting stego image: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    # ===== UTILITY FUNCTIONS =====
    def get_user_statistics(self, user_id):
        conn = self.get_connection()
        if not conn:
            return None
        
        cursor = conn.cursor()
        try:
            # Count messages
            cursor.execute("SELECT COUNT(*) FROM encrypted_messages WHERE user_id = %s", (user_id,))
            message_count = cursor.fetchone()[0]
            
            # Count files
            cursor.execute("SELECT COUNT(*) FROM encrypted_files WHERE user_id = %s", (user_id,))
            file_count = cursor.fetchone()[0]
            
            # Count images
            cursor.execute("SELECT COUNT(*) FROM stego_images WHERE user_id = %s", (user_id,))
            image_count = cursor.fetchone()[0]
            
            return {
                "messages": message_count,
                "files": file_count,
                "images": image_count
            }
        except Error as e:
            print(f"Error getting statistics: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    
    def test_connection(self):
        conn = self.get_connection()
        if conn:
            conn.close()
            return True
        return False