import whisper
import os
from deep_translator import GoogleTranslator
from gtts import gTTS
import sounddevice as sd
from scipy.io.wavfile import write
from playsound import playsound

# ---------- SETTINGS ----------
AUDIO_FILE = "input_voice.wav"
SAMPLE_RATE = 16000
MODEL_SIZE = "small"  # can be tiny, base, small, medium, large

# ---------- STEP 1: RECORD VOICE ----------
def record_voice(seconds=5):
    print(f"\n🎙️ Recording for {seconds} seconds... speak Tamil or English")
    print("👉 Start talking now...")
    audio_data = sd.rec(int(seconds * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
    sd.wait()
    write(AUDIO_FILE, SAMPLE_RATE, audio_data)
    print(f"✅ Audio recorded and saved to {AUDIO_FILE}")
    return AUDIO_FILE

# ---------- STEP 2: SPEECH TO TEXT (AUTO DETECT) ----------
def speech_to_text(file_path):
    print("\n🔍 Detecting language & transcribing...")
    model = whisper.load_model(MODEL_SIZE)
    result = model.transcribe(file_path, language=None)
    detected_lang = result["language"]
    text = result["text"].strip()
    print(f"✅ Detected Language: {detected_lang}")
    print(f"🗣️ Recognized Text: {text}")
    return text, detected_lang

# ---------- STEP 3: TRANSLATION ----------
def translate_text(source_text, source_lang):
    if source_lang.startswith("ta"):
        target_lang = "en"
    elif source_lang.startswith("en"):
        target_lang = "ta"
    else:
        target_lang = "en"
    print(f"\n🌐 Translating from {source_lang} → {target_lang}")
    translated_text = GoogleTranslator(source=source_lang, target=target_lang).translate(source_text)
    print(f"✅ Translated Text: {translated_text}")
    return translated_text, target_lang

# ---------- STEP 4: TEXT TO SPEECH ----------
def text_to_speech(text, lang_code):
    tts_lang = "ta" if lang_code.startswith("ta") else "en"
    output_file = "translated_voice.mp3"
    print(f"\n🔊 Generating speech output ({tts_lang})...")
    tts = gTTS(text=text, lang=tts_lang)
    tts.save(output_file)
    print(f"✅ Voice saved to {output_file}")
    try:
        playsound(output_file)
    except Exception as e:
        print(f"⚠️ Playsound issue: {e}")
        os.system(f"start {output_file}")

# ---------- MAIN FLOW ----------
if __name__ == "__main__":
    print("🗣️ Tamil ↔ English Voice Translator (Auto Language Detect)")
    print("-----------------------------------------------------------")

    choice = input("🎤 Do you want to record new audio (R) or use existing file (F)? : ").strip().lower()

    if choice == 'r':
        file_path = record_voice(seconds=5)
    elif choice == 'f':
        file_path = input("📁 Enter existing file name (with extension): ").strip()
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            exit()
    else:
        print("⚠️ Invalid choice! Defaulting to mic recording...")
        file_path = record_voice(seconds=5)

    # Speech → Text
    text, detected_lang = speech_to_text(file_path)

    # Translate
    translated_text, target_lang = translate_text(text, detected_lang)

    # Voice Output
    text_to_speech(translated_text, target_lang)

    print("\n✅ Translation Cycle Complete!")
    print("-----------------------------------------------------------")
