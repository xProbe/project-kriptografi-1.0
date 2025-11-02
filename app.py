import streamlit as st
import os
from dotenv import load_dotenv
from database.db_manager import DatabaseManager
from crypto.auth import AuthManager
from crypto.text_crypto import SuperEncryption
from crypto.image_stego import ImageSteganography
from crypto.file_crypto import FileCrypto
from PIL import Image
import io

load_dotenv()
DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

st.set_page_config(
    page_title="Crypto App",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_resource
def init_db():

    return DatabaseManager(
        host=DB_HOST,      
        user=DB_USER,          
        password=DB_PASSWORD,           
        database=DB_NAME  
    )

try:
    db = init_db()
    if not db.test_connection():
        st.error("❌ Gagal koneksi ke MySQL! Periksa konfigurasi database.")
except Exception as e:
    st.error(f"❌ Error database: {str(e)}")
    st.stop()

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'super_crypto_key' not in st.session_state:
    st.session_state.super_crypto_key = None

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2ca02c;
        margin-top: 1rem;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ===== LOGIN & REGISTER =====
def login_page():
    st.markdown('<p class="main-header">🔐 Aplikasi Kriptografi</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            st.subheader("Login")
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            
            if st.button("Login", use_container_width=True):
                if username and password:
                    user = db.get_user(username)
                    if user:
                        user_id, db_username, password_hash = user
                        if AuthManager.verify_password(password, password_hash):
                            st.session_state.logged_in = True
                            st.session_state.user_id = user_id
                            st.session_state.username = db_username
                            st.success("Login berhasil!")
                            st.rerun()
                        else:
                            st.error("Password salah!")
                    else:
                        st.error("Username tidak ditemukan!")
                else:
                    st.warning("Masukkan username dan password!")
        
        with tab2:
            st.subheader("Register")
            new_username = st.text_input("Username", key="reg_username")
            new_password = st.text_input("Password", type="password", key="reg_password")
            confirm_password = st.text_input("Konfirmasi Password", type="password", key="reg_confirm")
            
            if st.button("Register", use_container_width=True):
                if new_username and new_password and confirm_password:
                    if new_password == confirm_password:
                        if len(new_password) >= 6:
                            password_hash = AuthManager.hash_password(new_password)
                            if db.create_user(new_username, password_hash):
                                st.success("Registrasi berhasil! Silakan login.")
                            else:
                                st.error("Username sudah digunakan!")
                        else:
                            st.warning("Password minimal 6 karakter!")
                    else:
                        st.error("Password tidak cocok!")
                else:
                    st.warning("Lengkapi semua field!")
        
        # Info algoritma
        with st.expander("ℹ️ Informasi Algoritma Login"):
            info = AuthManager.get_hash_info()
            st.write(f"**Algoritma:** {info['algorithm']}")
            st.write(f"**Deskripsi:** {info['description']}")
            st.write("**Fitur:**")
            for feature in info['features']:
                st.write(f"- {feature}")

# ===== MAIN APP =====
def main_app():
    st.sidebar.title(f"👤 {st.session_state.username}")
    
    menu = st.sidebar.radio(
        "Menu",
        ["🏠 Home", "💬 Enkripsi Text", "🖼️ Steganografi", "📁 Enkripsi File", "📊 Riwayat"]
    )
    
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.super_crypto_key = None
        st.rerun()
    
    if menu == "🏠 Home":
        home_page()
    elif menu == "💬 Enkripsi Text":
        text_encryption_page()
    elif menu == "🖼️ Steganografi":
        steganography_page()
    elif menu == "📁 Enkripsi File":
        file_encryption_page()
    elif menu == "📊 Riwayat":
        history_page()

# ===== HOME PAGE =====
def home_page():
    st.markdown('<p class="main-header">Selamat Datang di Aplikasi Kriptografi</p>', unsafe_allow_html=True)
    
    st.write("""
    Aplikasi ini mengimplementasikan berbagai algoritma kriptografi untuk keamanan data:
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🔐 Fitur Keamanan")
        st.write("**1. Login dengan Bcrypt**")
        st.write("- Hashing password yang aman")
        st.write("- Automatic salt generation")
        st.write("- Resistant terhadap brute force")
        
        st.write("**2. Super Enkripsi Text**")
        st.write("- Kombinasi AES-256 + Caesar Cipher")
        st.write("- Enkripsi berlapis untuk keamanan maksimal")
        st.write("- Data tersimpan terenkripsi di database")
    
    with col2:
        st.write("**3. Steganografi Gambar**")
        st.write("- Sembunyikan pesan dalam gambar")
        st.write("- Menggunakan metode LSB")
        st.write("- Tidak terdeteksi secara visual")
        
        st.write("**4. Enkripsi File**")
        st.write("- Enkripsi file dengan ChaCha20")
        st.write("- Mendukung semua jenis file")
        st.write("- Cepat dan aman")
    
    st.markdown("---")
    st.info("📌 Pilih menu di sidebar untuk mulai menggunakan aplikasi!")

# ===== TEXT ENCRYPTION PAGE =====
def text_encryption_page():
    st.markdown('<p class="sub-header">💬 Super Enkripsi Text</p>', unsafe_allow_html=True)
    
    # Initialize atau ambil key dari session
    if st.session_state.super_crypto_key is None:
        crypto = SuperEncryption()
        st.session_state.super_crypto_key = crypto.get_key_base64()
    else:
        crypto = SuperEncryption.from_key_base64(st.session_state.super_crypto_key)
    
    tab1, tab2 = st.tabs(["Enkripsi", "Dekripsi"])
    
    with tab1:
        st.subheader("Enkripsi Pesan")
        plaintext = st.text_area("Masukkan pesan:", height=150)
        
        if st.button("🔒 Enkripsi", key="encrypt_btn"):
            if plaintext:
                encrypted = crypto.encrypt(plaintext)
                st.success("Pesan berhasil dienkripsi!")
                st.code(encrypted, language=None)
                
                # Simpan ke database
                db.save_encrypted_message(
                    st.session_state.user_id,
                    encrypted,
                    "Super Encryption (AES-256 + Caesar)"
                )
                st.info("✅ Pesan tersimpan di database")
            else:
                st.warning("Masukkan pesan terlebih dahulu!")
    
    with tab2:
        st.subheader("Dekripsi Pesan")
        ciphertext = st.text_area("Masukkan ciphertext:", height=150, key="decrypt_text")
        
        if st.button("🔓 Dekripsi", key="decrypt_btn"):
            if ciphertext:
                try:
                    decrypted = crypto.decrypt(ciphertext)
                    st.success("Pesan berhasil didekripsi!")
                    st.text_area("Hasil:", decrypted, height=150)
                except Exception as e:
                    st.error(f"Gagal dekripsi: {str(e)}")
            else:
                st.warning("Masukkan ciphertext terlebih dahulu!")
    
    # Info algoritma
    with st.expander("ℹ️ Informasi Algoritma"):
        info = SuperEncryption.get_algorithm_info()
        st.json(info)

# ===== STEGANOGRAPHY PAGE =====
def steganography_page():
    st.markdown('<p class="sub-header">🖼️ Steganografi Gambar</p>', unsafe_allow_html=True)
    
    stego = ImageSteganography()
    
    tab1, tab2 = st.tabs(["Sembunyikan Pesan", "Ekstrak Pesan"])
    
    with tab1:
        st.subheader("Sembunyikan Pesan dalam Gambar")
        
        uploaded_image = st.file_uploader("Upload Gambar (PNG/JPG)", type=['png', 'jpg', 'jpeg'])
        secret_message = st.text_area("Pesan yang akan disembunyikan:", height=100)
        
        if st.button("🔒 Sembunyikan Pesan"):
            if uploaded_image and secret_message:
                try:
                    # Encode message
                    stego_image = stego.encode_message(uploaded_image, secret_message)
                    
                    # Display
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write("**Gambar Original:**")
                        st.image(uploaded_image, use_container_width=True)
                    with col2:
                        st.write("**Gambar dengan Pesan Tersembunyi:**")
                        st.image(stego_image, use_container_width=True)
                    
                    # Convert ke bytes dan simpan
                    img_bytes = stego.image_to_bytes(stego_image)
                    db.save_stego_image(
                        st.session_state.user_id,
                        uploaded_image.name,
                        img_bytes
                    )
                    
                    # Download button
                    st.download_button(
                        label="📥 Download Gambar Stego",
                        data=img_bytes,
                        file_name=f"stego_{uploaded_image.name}",
                        mime="image/png"
                    )
                    
                    st.success("✅ Pesan berhasil disembunyikan dan tersimpan!")
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            else:
                st.warning("Upload gambar dan masukkan pesan!")
    
    with tab2:
        st.subheader("Ekstrak Pesan dari Gambar")
        
        uploaded_stego = st.file_uploader("Upload Gambar Stego", type=['png', 'jpg', 'jpeg'], key="extract")
        
        if st.button("🔓 Ekstrak Pesan"):
            if uploaded_stego:
                try:
                    message = stego.decode_message(uploaded_stego)
                    st.success("Pesan berhasil diekstrak!")
                    st.text_area("Pesan tersembunyi:", message, height=150)
                except Exception as e:
                    st.error(f"Gagal ekstrak: {str(e)}")
            else:
                st.warning("Upload gambar stego terlebih dahulu!")
    
    # Info algoritma
    with st.expander("ℹ️ Informasi Algoritma"):
        info = ImageSteganography.get_algorithm_info()
        st.json(info)

# ===== FILE ENCRYPTION PAGE =====
def file_encryption_page():
    st.markdown('<p class="sub-header">📁 Enkripsi File</p>', unsafe_allow_html=True)
    
    file_crypto = FileCrypto()
    
    tab1, tab2 = st.tabs(["Enkripsi File", "Dekripsi File"])
    
    with tab1:
        st.subheader("Enkripsi File")
        
        uploaded_file = st.file_uploader("Upload File (PDF, DOCX, ZIP, dll)", type=None)
        
        if st.button("🔒 Enkripsi File"):
            if uploaded_file:
                try:
                    # Read file
                    file_data = uploaded_file.read()
                    
                    # Encrypt
                    encrypted_data = file_crypto.encrypt_file(file_data)
                    
                    # Save to database
                    db.save_encrypted_file(
                        st.session_state.user_id,
                        uploaded_file.name,
                        encrypted_data,
                        "ChaCha20"
                    )
                    
                    st.success("✅ File berhasil dienkripsi dan tersimpan!")
                    
                    # Download button
                    st.download_button(
                        label="📥 Download File Terenkripsi",
                        data=encrypted_data,
                        file_name=f"encrypted_{uploaded_file.name}.enc",
                        mime="application/octet-stream"
                    )
                    
                    # Save key
                    st.warning("⚠️ Simpan key ini untuk dekripsi!")
                    st.code(file_crypto.get_key_base64())
                    
                except Exception as e:
                    st.error(f"Error: {str(e)}")
            else:
                st.warning("Upload file terlebih dahulu!")
    
    with tab2:
        st.subheader("Dekripsi File")
        
        encrypted_file = st.file_uploader("Upload File Terenkripsi (.enc)", type=['enc'], key="decrypt_file")
        decryption_key = st.text_input("Masukkan Key Dekripsi:", type="password")
        original_filename = st.text_input("Nama file original (misal: document.pdf):")
        
        if st.button("🔓 Dekripsi File"):
            if encrypted_file and decryption_key and original_filename:
                try:
                    # Create crypto instance dengan key
                    decrypt_crypto = FileCrypto.from_key_base64(decryption_key)
                    
                    # Read encrypted file
                    encrypted_data = encrypted_file.read()
                    
                    # Decrypt
                    decrypted_data = decrypt_crypto.decrypt_file(encrypted_data)
                    
                    st.success("✅ File berhasil didekripsi!")
                    
                    # Download button
                    st.download_button(
                        label="📥 Download File Original",
                        data=decrypted_data,
                        file_name=original_filename,
                        mime="application/octet-stream"
                    )
                    
                except Exception as e:
                    st.error(f"Gagal dekripsi: {str(e)}")
            else:
                st.warning("Lengkapi semua field!")
    
    # Info algoritma
    with st.expander("ℹ️ Informasi Algoritma"):
        info = FileCrypto.get_algorithm_info()
        st.json(info)

# ===== HISTORY PAGE =====
def history_page():
    st.markdown('<p class="sub-header">📊 Riwayat Enkripsi</p>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Pesan Text", "Gambar Stego", "File Terenkripsi"])
    
    with tab1:
        st.subheader("Riwayat Pesan Terenkripsi")
        messages = db.get_user_messages(st.session_state.user_id)
        
        if messages:
            for msg_id, encrypted, algorithm, created_at in messages:
                with st.expander(f"Pesan #{msg_id} - {created_at}"):
                    st.write(f"**Algoritma:** {algorithm}")
                    st.code(encrypted, language=None)
        else:
            st.info("Belum ada pesan terenkripsi")
    
    with tab2:
        st.subheader("Riwayat Gambar Steganografi")
        images = db.get_user_stego_images(st.session_state.user_id)
        
        if images:
            for img_id, filename, created_at in images:
                with st.expander(f"{filename} - {created_at}"):
                    # Get image data
                    img_data = db.get_stego_image_data(img_id)
                    if img_data:
                        _, img_bytes = img_data
                        st.image(img_bytes, caption=filename, use_container_width=True)
                        st.download_button(
                            label="📥 Download",
                            data=img_bytes,
                            file_name=filename,
                            mime="image/png",
                            key=f"download_img_{img_id}"
                        )
        else:
            st.info("Belum ada gambar steganografi")
    
    with tab3:
        st.subheader("Riwayat File Terenkripsi")
        files = db.get_user_files(st.session_state.user_id)
        
        if files:
            for file_id, filename, algorithm, created_at in files:
                with st.expander(f"{filename} - {created_at}"):
                    st.write(f"**Algoritma:** {algorithm}")
                    
                    # Get file data
                    file_data = db.get_file_data(file_id)
                    if file_data:
                        _, data = file_data
                        st.download_button(
                            label="📥 Download File Terenkripsi",
                            data=data,
                            file_name=f"{filename}.enc",
                            mime="application/octet-stream",
                            key=f"download_file_{file_id}"
                        )
        else:
            st.info("Belum ada file terenkripsi")

# ===== MAIN =====
if __name__ == "__main__":
    if not st.session_state.logged_in:
        login_page()
    else:
        main_app()