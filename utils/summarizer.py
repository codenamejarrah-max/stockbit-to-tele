import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

def summarize_news(title, content, source):
    """
    Summarizes the article content using Gemini Pro.
    Optimized for TTS (Text-to-Speech) in Bahasa Indonesia.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Error: Gemini API Key not found."

    # Force reload environment variables to catch .env changes
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")

    genai.configure(api_key=api_key)
    
    # Using Gemini 3 Flash Preview as requested
    model_name = 'gemini-3-flash-preview'
    model = genai.GenerativeModel(model_name)

    prompt = f"""
    Anda adalah asisten berita keuangan. Saya akan memberikan artikel berita pasar saham berjudul "{title}".
    
    Tolong buat ringkasan artikel ini menjadi naskah percakapan singkat yang sempurna untuk Text-to-Speech (TTS) dalam Bahasa Indonesia.
    
    Persyaratan:
    1. Mulailah dengan pembukaan sederhana seperti "Berikut adalah update pasar terbaru dari {source}" atau "Dalam berita {source} hari ini".
    2. Jaga agar panjangnya di bawah 500-600 kata maksimal.
    3. Gunakan bahasa yang sederhana dan jelas. Hindari tabel rumit atau poin-poin dalam string output; gunakan transisi alami (seperti "Beralih ke...", "Selanjutnya...").
    4. Fokus pada data yang paling berdampak bagi investor. Jika ada metrik nilai seperti perubahan %, fakta angka USD$ atau IDR, tolong tonjolkan. 
    5. PENTING: Gunakan format angka untuk semua nilai numerik (contoh: tulis "17%" bukan "tujuh belas persen", tulis "$12.000" bukan "dua belas ribu dolar").
    6. Jika artikel membahas beberapa perusahaan atau topik berbeda, pisahkan menjadi paragraf-paragraf yang jelas agar topik mudah dibedakan.
    7. Akhiri dengan teks sederhana: END


    KONTEN ARTIKEL:
    {content}
    """

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg:
            return "ERROR_429: Gemini Rate Limit Reached. Please wait a moment."
        return f"ERROR: {error_msg}"


