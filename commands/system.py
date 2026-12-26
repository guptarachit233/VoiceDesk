import os
import time
from pathlib import Path
from datetime import datetime
from io import BytesIO

import pyautogui
import win32clipboard
import win32con
from PIL import ImageGrab


def save_screenshot(image):
    folder = Path.home() / "Pictures" / "Screenshots"
    folder.mkdir(parents=True, exist_ok=True)

    filename = datetime.now().strftime(
        "Screenshot_%Y%m%d_%H%M%S_%f.png"
    )

    filepath = folder / filename
    image.save(filepath)

    print(f"Screenshot saved: {filepath}")


def copy_image_to_clipboard(image):
    output = BytesIO()
    image.convert("RGB").save(output, "BMP")

    dib_data = output.getvalue()[14:]

    win32clipboard.OpenClipboard()

    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(
            win32con.CF_DIB, dib_data
        )
    finally:
        win32clipboard.CloseClipboard()

    print("Screenshot copied to clipboard.")


def full_screenshot():
    image = pyautogui.screenshot()

    save_screenshot(image)
    copy_image_to_clipboard(image)


def partial_screenshot():
    # Clear previous clipboard content
    win32clipboard.OpenClipboard()

    try:
        win32clipboard.EmptyClipboard()
    finally:
        win32clipboard.CloseClipboard()

    print("Select the screen area using your mouse...")

    # Open Windows Snipping Tool
    pyautogui.hotkey("win", "shift", "s")

    # Wait up to 60 seconds for selection
    for _ in range(120):
        time.sleep(0.5)

        image = ImageGrab.grabclipboard()

        if hasattr(image, "save"):
            save_screenshot(image)
            print("Partial screenshot copied to clipboard.")
            return

    print("No screenshot selected or selection timed out.")


def system_command(command):
    command = command.lower().strip()

    lock_commands = [
        "lock my pc",
        "lock pc",
        "lock computer",
        "lock my computer",
        "lock laptop",
        "lock my laptop",
        "lock the computer",
        "lock the pc",
        "lock the laptop",
        "lock the system"
    ]

    if command in lock_commands:
        print("Locking computer...")
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return True

    # Check partial screenshot commands FIRST
    partial_phrases = [
        "partial screenshot",
        "screenshot of a part",
        "screenshot of part",
        "take a screenshot of a part",
        "take a screenshot of part",
        "capture a part of the screen",
        "capture part of the screen",
        "snipping tool",
        "snip screen",
        "take screenshot of a part",
        "take screenshot of part",
        "capture part of my screen",
        "take screen shot of a part",
        "take screen shot of part"

    ]

    if any(phrase in command for phrase in partial_phrases):
        try:
            partial_screenshot()
        except Exception as e:
            print(f"Partial screenshot error: {e}")

        return True

    # Full screenshot commands
    screenshot_phrases = [
        "take a screenshot",
        "take screenshot",
        "capture screen",
        "capture my screen",
        "capture screenshot"
    ]

    if any(phrase in command for phrase in screenshot_phrases):
        try:
            full_screenshot()
        except Exception as e:
            print(f"Screenshot error: {e}")

        return True

    return False