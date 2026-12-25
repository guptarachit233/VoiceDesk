import subprocess

APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe"
}


def open_app(command):
    command = command.lower().strip()

    for name, executable in APPS.items():
        if f"open {name}" in command:
            print(f"Opening {name}...")
            subprocess.Popen([executable])
            return True

    return False