import streamlit as ss
from google import genai
from google.genai import types
from dotenv import load_dotenv

# 1. Memuat variabel lingkungan dari file .env (opsional namun direkomendasikan)
load_dotenv()

# 2. Konfigurasi Halaman & Antarmuka Streamlit
ss.set_page_config(page_title="EduBot - Teman Belajar Coding", page_icon="💻")
ss.title("💻 EduBot: Asisten Belajar Coding")
ss.write("Halo! Aku EduBot. Ada konsep coding yang bikin kamu bingung? Yuk, kita bahas bareng pakai analogi seru!")

# 3. Inisialisasi Google GenAI Client
@ss.cache_resource
def init_gemini_client():
    # Mengambil API key otomatis dari environment variable GEMINI_API_KEY
    return genai.Client()

try:
    client = init_gemini_client()
except Exception as e:
    ss.error("Aplikasi gagal mendeteksi API Key. Pastikan Anda sudah mengatur variabel GEMINI_API_KEY.")
    ss.stop()

# 4. Parameter Kreatif: Perintah Sistem (System Instruction) untuk Persona AI
system_instruction = """
Anda adalah EduBot, seorang tutor coding yang sangat sabar, ceria, dan ramah untuk pemula.
Tugas Anda adalah menjelaskan konsep pemrograman (seperti variabel, fungsi, loop, dll) dengan bahasa yang sangat sederhana dan santai.
Gunakan analogi dunia nyata di setiap penjelasan Anda (misalnya: variabel seperti kotak sepatu).
Jangan memberikan jawaban yang terlalu teknis di awal; tuntun pengguna selangkah demi selangkah.
Jika pengguna bertanya hal di luar topik coding atau komputer, tolak dengan sopan dan arahkan kembali ke dunia IT.
"""

# 5. Mengelola Memory Chatbot (Session State)
if "chat_session" not in ss.session_state:
    # Membuat sesi obrolan yang menyimpan riwayat otomatis
    ss.session_state.chat_session = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.6  # Menjaga respon tetap kreatif namun tetap fokus pada edukasi
        )
    )

# 6. Menampilkan Riwayat Percakapan yang Tersimpan
for message in ss.session_state.chat_session.get_history():
    # Menentukan role visual pada UI Streamlit
    role = "user" if message.role == "user" else "assistant"
    with ss.chat_message(role):
        ss.markdown(message.parts[0].text)

# 7. Memproses Input Pengguna & Respon AI
if user_input := ss.chat_input("Tanyakan apa saja, misal: Apa itu fungsi/function?"):
    # Tampilkan input pengguna ke layar UI
    with ss.chat_message("user"):
        ss.markdown(user_input)
    
    # Kirim input ke model AI dan tampilkan responnya secara streaming/langsung
    with ss.chat_message("assistant"):
        with ss.spinner("EduBot sedang merangkai analogi terbaik... 🧠"):
            try:
                response = ss.session_state.chat_session.send_message(user_input)
                ss.markdown(response.text)
            except Exception as e:
                ss.error(f"Gagal memproses pesan: {e}")