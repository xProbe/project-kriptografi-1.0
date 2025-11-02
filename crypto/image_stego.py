from PIL import Image
import io

class ImageSteganography:

    
    def __init__(self):
        self.delimiter = "####END####" 
    
    def text_to_binary(self, text: str) -> str:
        binary = ''.join(format(ord(char), '08b') for char in text)
        return binary
    
    def binary_to_text(self, binary: str) -> str:
        chars = [binary[i:i+8] for i in range(0, len(binary), 8)]
        text = ''.join(chr(int(char, 2)) for char in chars if len(char) == 8)
        return text
    
    def encode_message(self, image_path, message: str) -> Image.Image:
  
        # Load image
        if isinstance(image_path, str):
            img = Image.open(image_path)
        else:
            img = Image.open(image_path)
        
        # Convert ke RGB jika perlu
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Tambahkan delimiter ke pesan
        message_with_delimiter = message + self.delimiter
        binary_message = self.text_to_binary(message_with_delimiter)
        
        # Cek apakah gambar cukup besar
        max_bytes = img.width * img.height * 3  # 3 channel RGB
        if len(binary_message) > max_bytes:
            raise ValueError("Pesan terlalu panjang untuk gambar ini!")
        
        # Get pixel data
        pixels = list(img.getdata())
        new_pixels = []
        
        message_index = 0
        for pixel in pixels:
            if message_index < len(binary_message):
                # Modify pixel RGB values
                r, g, b = pixel
                
                # Modify red channel
                if message_index < len(binary_message):
                    r = (r & 0xFE) | int(binary_message[message_index])
                    message_index += 1
                
                # Modify green channel
                if message_index < len(binary_message):
                    g = (g & 0xFE) | int(binary_message[message_index])
                    message_index += 1
                
                # Modify blue channel
                if message_index < len(binary_message):
                    b = (b & 0xFE) | int(binary_message[message_index])
                    message_index += 1
                
                new_pixels.append((r, g, b))
            else:
                new_pixels.append(pixel)
        
        # Create new image dengan pixel yang sudah dimodifikasi
        stego_img = Image.new(img.mode, img.size)
        stego_img.putdata(new_pixels)
        
        return stego_img
    
    def decode_message(self, image_path) -> str:
 
        # Load image
        if isinstance(image_path, str):
            img = Image.open(image_path)
        else:
            img = Image.open(image_path)
        
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Extract binary data dari LSB
        binary_message = ""
        pixels = list(img.getdata())
        
        for pixel in pixels:
            r, g, b = pixel
            binary_message += str(r & 1)
            binary_message += str(g & 1)
            binary_message += str(b & 1)
        
        # Convert binary ke text
        message = self.binary_to_text(binary_message)
        
        # Cari delimiter dan ambil pesan sebelumnya
        if self.delimiter in message:
            message = message[:message.index(self.delimiter)]
            return message
        else:
            raise ValueError("Tidak ada pesan tersembunyi atau gambar corrupt!")
    
    def image_to_bytes(self, img: Image.Image, format='PNG') -> bytes:
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format=format)
        return img_byte_arr.getvalue()
    
    def bytes_to_image(self, img_bytes: bytes) -> Image.Image:
        return Image.open(io.BytesIO(img_bytes))
    
    @staticmethod
    def get_algorithm_info():
        return {
            "name": "LSB Steganography",
            "method": "Least Significant Bit",
            "description": "Menyembunyikan pesan dalam bit terakhir pixel gambar",
            "detection": "Sangat sulit dideteksi secara visual",
            "capacity": "1 bit per channel RGB per pixel",
            "features": [
                "Tidak mengubah ukuran file secara signifikan",
                "Perubahan warna tidak terlihat mata manusia",
                "Pesan dapat berupa text atau data binary"
            ]
        }