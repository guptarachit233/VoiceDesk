from datetime import datetime
import pyttsx3
import tkinter as tk

engine = pyttsx3.init()


def show_popup(current_time):
    popup = tk.Tk()
    popup.overrideredirect(True)
    popup.attributes("-topmost", True)
    popup.configure(bg="#202020")

    width = 280
    height = 100
    x = popup.winfo_screenwidth() - width - 30
    y = 60

    popup.geometry(f"{width}x{height}+{x}+{y}")

    tk.Label(
        popup,
        text="VoiceDesk",
        font=("Segoe UI", 11),
        fg="#aaaaaa",
        bg="#202020"
    ).pack(pady=(10, 0))

    tk.Label(
        popup,
        text=current_time,
        font=("Segoe UI", 24, "bold"),
        fg="white",
        bg="#202020"
    ).pack()

    popup.after(4000, popup.destroy)
    popup.update()

    engine.say(f"The current time is {current_time}")
    engine.runAndWait()

    popup.mainloop()


def show_time(query):
    if "time" in query.lower():
        current_time = datetime.now().strftime("%I:%M %p")
        print(f"Current time: {current_time}")
        show_popup(current_time)
        return True

    return False