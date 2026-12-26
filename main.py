
import keyboard
import sounddevice as sd
import numpy as np
import webbrowser
import threading
import time
import re


from scipy.signal import resample_poly
from scipy.io.wavfile import write
from urllib.parse import quote_plus
from faster_whisper import WhisperModel

from commands.browser import (
    open_website,
    split_search_command,
    search_website
)

from commands.apps import (
    open_app,
    close_app,
    minimize_app,
    maximize_app
)

from commands.time import show_time
from commands.tray import start_tray
from commands.volume import control_volume
from commands.system import system_command
from commands.assistant_ui import VoiceDeskUI


SAMPLE_RATE = 16000
HOTKEY = "ctrl+space"
MAX_RECORDING_SECONDS = 30
RECORDING_INTERVAL = 50
CORRECTION_WINDOW = 3


def listen_and_transcribe(model, ui):

    print("Listening... release Ctrl + Space to stop.")
    ui.set_state("listening")

    capture_rate = 48000
    microphone_device = sd.default.device[0]
    print("Using microphone:", sd.query_devices(microphone_device)["name"])

    recording = sd.rec(
        int(MAX_RECORDING_SECONDS * capture_rate),
        samplerate=capture_rate,
        channels=1,
        dtype="float32",
        device=microphone_device
    )

    frames = 0

    while (
        keyboard.is_pressed("ctrl")
        and keyboard.is_pressed("space")
        and frames < len(recording)
    ):
        sd.sleep(RECORDING_INTERVAL)

        frames += int(
            capture_rate * RECORDING_INTERVAL / 1000
        )

    if frames < capture_rate // 4:
        sd.stop()
        print("Recording too short. Try again.")
        return None

    # Keep a short tail after releasing the hotkey.
    tail_frames = int(capture_rate * 0.3)
    frames = min(frames + tail_frames, len(recording))

    sd.sleep(300)
    sd.stop()

    audio = np.ascontiguousarray(
        recording[:frames, 0]
    )

    # Convert 48 kHz audio to 16 kHz for Whisper.
    audio = resample_poly(audio, 1, 3)
    audio = np.ascontiguousarray(audio, dtype=np.float32)
    
    # Save the exact audio sent to Whisper for debugging.
    #write("debug_audio.wav", 16000, audio)
    #print("Debug audio saved: debug_audio.wav")
    
    print("Processing speech...")
    ui.set_state("processing")

    segments, _ = model.transcribe(
        audio,
        language="en",
        task="transcribe",
        vad_filter=True,
        beam_size=8,
        best_of=5,
        temperature=0.0,
        condition_on_previous_text=False
    )

    query = " ".join(
        segment.text.strip()
        for segment in segments
    ).strip()

    # Detect excessive repetition in transcription
    words = re.findall(r"\b[\w']+\b", query.lower())

    for phrase_size in range(1, 6):

        for i in range(len(words) - phrase_size * 4 + 1):

            phrase = words[i:i + phrase_size]

            if all(
                words[
                    i + j * phrase_size:
                    i + (j + 1) * phrase_size
                ] == phrase
                for j in range(1, 4)
            ):
                print("Repetitive transcription detected.")
                print("Please speak again.")
                return ""

    return query



def wait_for_correction(query, model, ui):

    replacement_prefixes = [
        "edit it as ",
        "change it to ",
        "replace it with ",
        "correct it to "
    ]

    full_command_prefixes = [
        "open ",
        "launch ",
        "go to ",
        "search for ",
        "look up ",
        "find ",
        "close ",
        "closed ",
        "minimize ",
        "maximize "
    ]

    while True:

        print(
            f"You have {CORRECTION_WINDOW} seconds "
            f"to add or correct your command."
        )

        deadline = time.monotonic() + CORRECTION_WINDOW
        correction_started = False

        while time.monotonic() < deadline:

            if (
                keyboard.is_pressed("ctrl")
                and keyboard.is_pressed("space")
            ):
                correction_started = True
                break

            time.sleep(0.03)

        if not correction_started:
            break

        correction = listen_and_transcribe(model, ui)

        if not correction or not correction.strip():
            print("No valid correction detected.")
            ui.set_recognized(query)
            ui.set_state("processing")
            continue

        correction = correction.strip()
        print(f"Correction recognized: {correction}")

        correction_lower = correction.lower()
        updated = False

        # Explicit replacement
        for prefix in replacement_prefixes:

            if correction_lower.startswith(prefix):
                new_query = correction[len(prefix):].strip()

                if new_query:
                    query = new_query
                    updated = True
                    print("Previous command replaced.")

                break

        # Explicit addition
        if not updated and correction_lower.startswith("add "):

            addition = correction[4:].strip()

            if addition:
                query = query.rstrip(" .") + " " + addition
                updated = True
                print("Correction appended.")

        # Recognize a new full command
        if not updated:

            clean_correction = correction_lower.replace(",", " ")
            clean_correction = " ".join(clean_correction.split())

            if clean_correction.startswith("closed "):
                clean_correction = (
                    "close " + clean_correction[len("closed "):]
                )

            if any(
                clean_correction.startswith(prefix)
                for prefix in full_command_prefixes
            ):
                query = clean_correction
                updated = True
                print("Previous command replaced.")

        # Do not append unclear speech
        if not updated:
            print("Unclear correction ignored. Please try again.")

        print(f"Updated command: {query}")

        ui.set_recognized(query)
        ui.set_state("processing")

    print(f"Final command: {query}")

    return query



def execute_command(query, ui):
    
    #Fix punctuation after command words
    query = query.strip()

    query = re.sub(
        r"^(open|launch|close|minimize|maximize)\s*[,;:]\s*",
        r"\1 ",
        query,
        flags=re.IGNORECASE
    )
    # Normalize common Notepad misrecognitions
    query = re.sub(
        r"^(open|launch|close|minimize|maximize)\s+"
        r"(?:note[\s-]*pad|node[\s-]*pad|"
        r"note[\s-]*(?:bag|head|side|pedal|paddle|tag|pattern|thread)|"
        r"node[\s-]*(?:bed|tag))"
        r"[.!?]?$",
        r"\1 notepad",
        query,
        flags=re.IGNORECASE
    )

    # Application and system commands

    if maximize_app(query):
        ui.set_response("Application maximized.")
        return

    if minimize_app(query):
        ui.set_response("Application minimized.")
        return

    if close_app(query):
        ui.set_response("Application closed.")
        return

    if control_volume(query):
        ui.set_response("Volume command completed.")
        return

    if system_command(query):
        ui.set_response("System command completed.")
        return

    if show_time(query):
        ui.set_response("Showing the current time.")
        return

    # Website-specific search

    website, search_term = split_search_command(query)

    if website and search_term:

        if website.lower().strip() in [
            "google",
            "google chrome",
            "chrome"
        ]:
            open_app("open google chrome")
            time.sleep(1)

        search_website(website, search_term)

        ui.set_response(
            f"Searching {website} for: {search_term}"
        )
        return

    # Open application

    if open_app(query):
        ui.set_response("Opening application.")
        return

    # Open website

    if open_website(query):
        ui.set_response("Opening website.")
        return

    # Google search fallback

    search_term = query.strip()

    prefixes = [
        "search for ",
        "search ",
        "look up ",
        "find "
    ]

    for prefix in prefixes:

        if search_term.lower().startswith(prefix):
            search_term = search_term[len(prefix):].strip()
            break

    print(f"Searching: {search_term}")

    webbrowser.open(
        "https://www.google.com/search?q="
        + quote_plus(search_term)
    )

    ui.set_response(
        f"Searching the web for: {search_term}"
    )


def voice_assistant(ui):

    print("Loading speech recognition model...")

    model = WhisperModel(
        "base.en",
        device="cpu",
        compute_type="int8"
    )

    print("VoiceDesk ready. Hold Ctrl + Space to speak.")
    print("Press Ctrl + C to exit.")

    while True:

        keyboard.wait(HOTKEY)

        try:

            query = listen_and_transcribe(model, ui)

            if query is None:
                ui.set_state("ready")
                continue

            if not query:
                print("No speech detected.")
                ui.set_recognized("No speech detected.")
                time.sleep(1.5)
                ui.set_state("ready")
                continue

            print(f"Recognized: {query}")

            ui.set_recognized(query)

            # Wait for voice corrections
            query = wait_for_correction(query, model, ui)

            # Execute the final command
            execute_command(query, ui)

        except Exception as e:

            sd.stop()

            print(f"VoiceDesk error: {e}")
            ui.set_state("error", str(e))


if __name__ == "__main__":

    ui = VoiceDeskUI()

    # Start system tray
    threading.Thread(
        target=start_tray,
        daemon=True
    ).start()

    # Start voice assistant in background
    threading.Thread(
        target=voice_assistant,
        args=(ui,),
        daemon=True
    ).start()

    # Keep Tkinter on the main thread
    ui.run()
