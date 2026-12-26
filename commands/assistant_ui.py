
import tkinter as tk
import math
import queue

from PIL import Image, ImageDraw, ImageTk


class VoiceDeskUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        self.transparent = "#010203"
        self.root.configure(bg=self.transparent)
        self.root.wm_attributes("-transparentcolor", self.transparent)

        self.size = 76
        self.phase = 0
        self.photo = None
        self.panel = None
        self.wave_canvas = None
        self.wave_phase = 0

        # Thread-safe communication with main.py
        self.events = queue.Queue()

        self.canvas = tk.Canvas(
            self.root,
            width=self.size,
            height=self.size,
            bg=self.transparent,
            highlightthickness=0
        )
        self.canvas.pack()

        x = self.root.winfo_screenwidth() - 95
        y = self.root.winfo_screenheight() - 115
        self.root.geometry(f"{self.size}x{self.size}+{x}+{y}")

        self.canvas.bind("<Button-1>", self.show_panel)

        self.animate_button()
        self.process_events()

    # Floating microphone button
    def create_button(self, pulse):
        image = Image.new("RGBA", (self.size, self.size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        intensity = int(85 + pulse * 45)

        draw.ellipse(
            (13, 13, 63, 63),
            fill="#202535",
            outline=(intensity, intensity, 175 + int(pulse * 50)),
            width=2
        )

        draw.rounded_rectangle(
            (34, 25, 42, 41),
            radius=4,
            fill="#F1F2F7"
        )

        draw.arc(
            (29, 29, 47, 48),
            0, 180,
            fill="#B5BEDD",
            width=2
        )

        draw.line((38, 48, 38, 53), fill="#B5BEDD", width=2)
        draw.line((33, 53, 43, 53), fill="#B5BEDD", width=2)

        return ImageTk.PhotoImage(image)

    def animate_button(self):
        pulse = (math.sin(self.phase) + 1) / 2
        self.photo = self.create_button(pulse)

        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)

        self.phase += 0.045
        self.root.after(60, self.animate_button)

    # Main assistant panel
    def show_panel(self, event=None):
        if self.panel and self.panel.winfo_exists():
            self.panel.deiconify()
            self.panel.lift()
            return

        self.panel = tk.Toplevel(self.root)
        self.panel.overrideredirect(True)
        self.panel.attributes("-topmost", True)
        self.panel.configure(bg="#151923")

        width = 600
        height = 190

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        x = (screen_width - width) // 2
        y = screen_height - height - 65

        self.panel.geometry(f"{width}x{height}+{x}+{y}")

        self.panel_canvas = tk.Canvas(
            self.panel,
            width=width,
            height=height,
            bg="#151923",
            highlightthickness=0
        )
        self.panel_canvas.pack(fill="both", expand=True)

        self.panel_canvas.create_polygon(
            20, 0, width - 20, 0,
            width, 20, width, height - 20,
            width - 20, height, 20, height,
            0, height - 20, 0, 20,
            smooth=True,
            fill="#202535",
            outline="#414A68",
            width=1
        )

        self.panel_canvas.create_text(
            30, 27,
            text="●",
            fill="#A5A9E8",
            font=("Segoe UI", 13)
        )

        self.panel_canvas.create_text(
            50, 27,
            text="VoiceDesk",
            fill="#F1F2F7",
            font=("Segoe UI", 12, "bold"),
            anchor="w"
        )

        close = tk.Label(
            self.panel,
            text="×",
            font=("Segoe UI", 20),
            fg="#A7ADBF",
            bg="#202535",
            cursor="hand2"
        )
        close.place(x=555, y=10, width=30, height=30)
        close.bind("<Button-1>", self.hide_panel)

        self.wave_canvas = tk.Canvas(
            self.panel,
            width=300,
            height=65,
            bg="#202535",
            highlightthickness=0
        )
        self.wave_canvas.place(x=150, y=48)

        self.status_label = tk.Label(
            self.panel,
            text="READY WHEN YOU ARE",
            font=("Segoe UI", 11, "bold"),
            fg="#C1C7E0",
            bg="#202535"
        )
        self.status_label.place(relx=0.5, y=145, anchor="center")

        self.detail_label = tk.Label(
            self.panel,
            text="Press Ctrl + Space to speak",
            font=("Segoe UI", 10),
            fg="#929AAF",
            bg="#202535",
            wraplength=520
        )
        self.detail_label.place(relx=0.5, y=110, anchor="center")

        self.wave_phase = 0
        self.animate_waves()

    # Animated sound waves
    def animate_waves(self):
        if not self.panel or not self.panel.winfo_exists():
            return

        if not self.wave_canvas or not self.wave_canvas.winfo_exists():
            return

        self.wave_canvas.delete("all")

        center_y = 32
        bar_count = 31
        bar_width = 4
        gap = 5

        total_width = bar_count * (bar_width + gap) - gap
        start_x = (300 - total_width) // 2

        for i in range(bar_count):
            wave = math.sin(self.wave_phase + i * 0.38)
            height = 8 + abs(wave) * 35

            x = start_x + i * (bar_width + gap)

            self.wave_canvas.create_line(
                x,
                center_y - height / 2,
                x,
                center_y + height / 2,
                fill="#9B9FE8" if i % 2 == 0 else "#777FC2",
                width=bar_width,
                capstyle=tk.ROUND
            )

        self.wave_phase += 0.18
        self.panel.after(45, self.animate_waves)

    # These methods can be called from main.py
    def set_state(self, state, detail=""):
        self.events.put(("state", state, detail))

    def set_recognized(self, text):
        self.events.put(("recognized", text))

    def set_response(self, text):
        self.events.put(("response", text))

    # Process UI updates on the Tkinter thread
    def process_events(self):
        try:
            while True:
                event = self.events.get_nowait()

                if event[0] == "state":
                    self.show_panel()
                    self.update_display(event[1], event[2])

                elif event[0] == "recognized":
                    self.show_panel()
                    self.update_display("recognized", event[1])

                elif event[0] == "response":
                    self.show_panel()
                    self.update_display("response", event[1])

        except queue.Empty:
            pass

        self.root.after(50, self.process_events)

    def update_display(self, state, detail=""):
        if not self.panel or not self.panel.winfo_exists():
            self.show_panel()

        if state == "listening":
            self.status_label.config(
                text="LISTENING...",
                fg="#B8B8F0"
            )
            self.detail_label.config(
                text="I'm listening. Speak now.",
                fg="#929AAF"
            )

        elif state == "processing":
            self.status_label.config(
                text="PROCESSING...",
                fg="#B8B8F0"
            )
            self.detail_label.config(
                text="Understanding your request...",
                fg="#929AAF"
            )

        elif state == "recognized":
            self.status_label.config(
                text="I HEARD",
                fg="#B8B8F0"
            )
            self.detail_label.config(
                text=detail or "No speech detected.",
                fg="#F1F2F7"
            )

        elif state == "response":
            self.status_label.config(
                text="VOICE DESK",
                fg="#B8B8F0"
            )
            self.detail_label.config(
                text=detail,
                fg="#F1F2F7"
            )

        elif state == "ready":
            self.status_label.config(
                text="READY WHEN YOU ARE",
                fg="#C1C7E0"
            )
            self.detail_label.config(
                text="Press Ctrl + Space to speak",
                fg="#929AAF"
            )

    def hide_panel(self, event=None):
        if self.panel and self.panel.winfo_exists():
            self.panel.withdraw()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    ui = VoiceDeskUI()
    ui.run()
