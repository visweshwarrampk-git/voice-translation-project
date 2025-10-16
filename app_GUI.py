import whisper
import os
from tkinter import *
from tkinter import filedialog, messagebox
from deep_translator import GoogleTranslator
from gtts import gTTS
from playsound import playsound
import sounddevice as sd
from scipy.io.wavfile import write
import threading

# ---------------- Settings ----------------
MODEL_SIZE = "small"
SAMPLE_RATE = 16000
AUDIO_FILE = "input_voice.wav"
TRANSLATED_FILE = "translated_voice.mp3"

# ---------------- Core Functions ----------------
def record_voice():
    """Record from mic"""
    try:
        status_label.config(text="🎙️ Recording... speak Tamil or English")
        window.update()
        audio_data = sd.rec(int(5 * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
        sd.wait()
        write(AUDIO_FILE, SAMPLE_RATE, audio_data)
        status_label.config(text="✅ Audio recorded successfully!")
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
        status_label.config(text="🔍 Detecting language & transcribing...")
        window.update()

        model = whisper.load_model(MODEL_SIZE)
        result = model.transcribe(file_path, language=None)
        detected_lang = result["language"]
        text = result["text"].strip()

        output_text.delete(1.0, END)
        output_text.insert(END, f"Detected Language: {detected_lang}\nOriginal: {text}\n")

        if detected_lang.startswith("ta"):
            target = "en"
        elif detected_lang.startswith("en"):
            target = "ta"
        else:
            target = "en"

        status_label.config(text=f"🌐 Translating from {detected_lang} → {target}")
        window.update()

        translated_text = GoogleTranslator(source=detected_lang, target=target).translate(text)
        output_text.insert(END, f"\nTranslated ({target}): {translated_text}\n")

        status_label.config(text="🔊 Generating voice output...")
        tts_lang = "ta" if target.startswith("ta") else "en"
        tts = gTTS(text=translated_text, lang=tts_lang)
        tts.save(TRANSLATED_FILE)
        playsound(TRANSLATED_FILE)

        status_label.config(text="✅ Translation complete!")
    except Exception as e:
        messagebox.showerror("Error", f"Processing failed: {e}")
        status_label.config(text="❌ Error during processing.")

# ---------------- GUI Setup ----------------
window = Tk()
window.title("🎧 Tamil ↔ English Voice Translator")
window.geometry("600x400")
window.configure(bg="#121212")

Label(window, text="Tamil ↔ English Voice Translator", font=("Arial", 16, "bold"), fg="#00FFCC", bg="#121212").pack(pady=10)

btn_frame = Frame(window, bg="#121212")
btn_frame.pack(pady=20)

record_btn = Button(btn_frame, text="🎙️ Record Voice", font=("Arial", 14), bg="#1DB954", fg="white", width=15, command=record_voice)
record_btn.grid(row=0, column=0, padx=10)

file_btn = Button(btn_frame, text="📁 Choose File", font=("Arial", 14), bg="#007BFF", fg="white", width=15, command=choose_file)
file_btn.grid(row=0, column=1, padx=10)

output_text = Text(window, wrap=WORD, height=10, width=65, bg="#222", fg="white", font=("Consolas", 11))
output_text.pack(pady=10)

status_label = Label(window, text="💬 Ready to start!", font=("Arial", 12), fg="#AAAAAA", bg="#121212")
status_label.pack(pady=5)

window.mainloop()
