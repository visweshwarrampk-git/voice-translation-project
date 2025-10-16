import whisper
import os
from tkinter import *
from tkinter import filedialog, messagebox, ttk
from deep_translator import GoogleTranslator
from gtts import gTTS
import sounddevice as sd
from scipy.io.wavfile import write
import threading

# ---------------- Settings ----------------
MODEL_SIZE = "small"
SAMPLE_RATE = 16000
AUDIO_FILE = "input_voice.wav"
TRANSLATED_FILE = "translated_voice.mp3"

# ---------------- Supported Languages ----------------
languages = {
    "Auto Detect": "auto",
    "Tamil": "ta",
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
    "Kannada": "kn",
    "Malayalam": "ml"
}

# ---------------- Core Functions ----------------
def record_voice():
    """Record from mic"""
    try:
        status_label.config(text="🎙️ Recording... speak now!")
        window.update()
        audio_data = sd.rec(int(5 * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
        sd.wait()
        write(AUDIO_FILE, SAMPLE_RATE, audio_data)
        status_label.config(text="✅ Recording done!")
        process_audio(AUDIO_FILE)
    except Exception as e:
        messagebox.showerror("Error", f"Recording failed: {e}")

def choose_file():
    """Pick existing audio file"""
    file_path = filedialog.askopenfilename(
        title="Select an audio file", 
        filetypes=[("Audio Files", "*.wav *.mp3 *.m4a *.flac")]
    )
    if file_path:
        status_label.config(text=f"📁 Selected file: {os.path.basename(file_path)}")
        process_audio(file_path)

def process_audio(file_path):
    """Transcribe + Translate + Speak"""
    threading.Thread(target=lambda: run_translation(file_path)).start()

def run_translation(file_path):
    try:
        status_label.config(text="🧠 Transcribing... please wait")
        window.update()

        model = whisper.load_model(MODEL_SIZE)
        result = model.transcribe(file_path, language=None)
        detected_lang = result["language"]
        text = result["text"].strip()

        output_text.delete(1.0, END)
        output_text.insert(END, f"🗣️ Detected Language: {detected_lang}\nOriginal: {text}\n\n")

        # User dropdown selections
        source_choice = src_combo.get()
        target_choice = tgt_combo.get()
        src_lang_code = languages.get(source_choice, "auto")
        tgt_lang_code = languages.get(target_choice, "en")

        # If user selected Auto Detect, use Whisper detected language
        if src_lang_code == "auto":
            src_lang_code = detected_lang

        status_label.config(text=f"🌐 Translating {src_lang_code} → {tgt_lang_code}")
        window.update()

        translated_text = GoogleTranslator(source=src_lang_code, target=tgt_lang_code).translate(text)
        output_text.insert(END, f"💬 Translated Text ({target_choice}): {translated_text}\n\n")

        # Voice output
        status_label.config(text="🔊 Generating voice output...")
        tts = gTTS(text=translated_text, lang=tgt_lang_code)
        tts.save(TRANSLATED_FILE)
        os.system(f'start {TRANSLATED_FILE}')

        status_label.config(text="✅ Translation complete!")
    except Exception as e:
        messagebox.showerror("Error", f"Processing failed: {e}")
        status_label.config(text="❌ Error during processing.")

# ---------------- GUI Setup ----------------
window = Tk()
window.title("🌍 Multi-Language Voice Translator")
window.geometry("650x500")
window.configure(bg="#121212")

Label(window, text="🌍 AI Multi-Language Voice Translator", font=("Arial", 18, "bold"), fg="#00FFCC", bg="#121212").pack(pady=10)

# Dropdown section
dropdown_frame = Frame(window, bg="#121212")
dropdown_frame.pack(pady=10)

Label(dropdown_frame, text="Source Language:", font=("Arial", 12), fg="white", bg="#121212").grid(row=0, column=0, padx=10)
src_combo = ttk.Combobox(dropdown_frame, values=list(languages.keys()), width=15)
src_combo.set("Auto Detect")
src_combo.grid(row=0, column=1)

Label(dropdown_frame, text="Target Language:", font=("Arial", 12), fg="white", bg="#121212").grid(row=0, column=2, padx=10)
tgt_combo = ttk.Combobox(dropdown_frame, values=list(languages.keys()), width=15)
tgt_combo.set("English")
tgt_combo.grid(row=0, column=3)

# Buttons
btn_frame = Frame(window, bg="#121212")
btn_frame.pack(pady=20)

record_btn = Button(btn_frame, text="🎙️ Record Voice", font=("Arial", 14), bg="#1DB954", fg="white", width=15, command=record_voice)
record_btn.grid(row=0, column=0, padx=10)

file_btn = Button(btn_frame, text="📁 Choose File", font=("Arial", 14), bg="#007BFF", fg="white", width=15, command=choose_file)
file_btn.grid(row=0, column=1, padx=10)

# Output Text
output_text = Text(window, wrap=WORD, height=12, width=70, bg="#222", fg="white", font=("Consolas", 11))
output_text.pack(pady=10)

# Status
status_label = Label(window, text="💬 Ready to start!", font=("Arial", 12), fg="#AAAAAA", bg="#121212")
status_label.pack(pady=5)

window.mainloop()
