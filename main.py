import keyboard
import sounddevice as sd
import numpy as np
import webbrowser
from urllib.parse import quote_plus
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
HOTKEY = "ctrl+space"

print("Loading speech recognition model...")
model = WhisperModel("base", device="cpu", compute_type="int8")

print("VoiceDesk ready. Hold Ctrl + Space to speak.")
print("Press Ctrl + C to exit.")

while True:
    keyboard.wait(HOTKEY)

    print("Listening... release the keys to search.")
    recording = sd.rec(
        int(30 * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )

    frames = 0
    while keyboard.is_pressed("space") and frames < len(recording):
        sd.sleep(50)
        frames += int(SAMPLE_RATE * 0.05)

    sd.stop()

    if frames < SAMPLE_RATE // 4:
        continue

    audio = np.ascontiguousarray(recording[:frames, 0])
    segments, _ = model.transcribe(audio, vad_filter=True)
    query = " ".join(segment.text.strip() for segment in segments).strip()

    if query:
        print(f"Searching: {query}")
        webbrowser.open(
            "https://www.google.com/search?q=" + quote_plus(query)
        )
    else:
        print("No speech detected.")

    if keyboard.is_pressed("ctrl+c"):
        break