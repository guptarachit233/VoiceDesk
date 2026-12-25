import os
import pystray
from PIL import Image, ImageDraw


def start_tray():
    image = Image.new("RGB", (64, 64), "#171717")
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (23, 8, 41, 38),
        radius=9,
        fill="#00D4FF"
    )
    draw.arc((15, 18, 49, 49), 0, 180, fill="white", width=4)
    draw.line((32, 49, 32, 57), fill="white", width=4)
    draw.line((22, 57, 42, 57), fill="white", width=4)

    def exit_app(icon, item):
        icon.stop()
        os._exit(0)

    menu = pystray.Menu(
        pystray.MenuItem("Exit VoiceDesk", exit_app)
    )

    icon = pystray.Icon("VoiceDesk", image, "VoiceDesk", menu)
    icon.run()