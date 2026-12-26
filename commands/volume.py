
import re
from pycaw.pycaw import AudioUtilities


def get_volume_control():
    speakers = AudioUtilities.GetSpeakers()
    return speakers.EndpointVolume


def control_volume(command):
    command = re.sub(r"[^a-z0-9\s]", "", command.lower()).strip()
    words = command.split()

    try:
        volume = get_volume_control()
        current = volume.GetMasterVolumeLevelScalar()

        # Increase volume
        if (
            "increase volume" in command
            or "increase the volume" in command
            or "volume up" in command
            or "raise volume" in command
            or ("volume" in words and "increase" in words)
        ):
            volume.SetMute(0, None)
            volume.SetMasterVolumeLevelScalar(min(current + 0.10, 1.0), None)

        # Decrease volume
        elif (
            "decrease volume" in command
            or "decrease the volume" in command
            or "volume down" in command
            or "lower volume" in command
            or ("volume" in words and "decrease" in words)
        ):
            volume.SetMasterVolumeLevelScalar(max(current - 0.10, 0.0), None)

        # Mute
        elif "mute" in words:
            volume.SetMute(1, None)

        # Unmute
        elif "unmute" in words:
            volume.SetMute(0, None)

        else:
            return False

        print("Volume command executed successfully.")
        return True

    except Exception as e:
        print(f"Volume control error: {e}")
        return True
