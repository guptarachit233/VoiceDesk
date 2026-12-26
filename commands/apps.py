import os
import json
import subprocess
import pygetwindow as gw


def normalize(text):
    return " ".join(text.lower().strip().split())


def get_installed_apps():
    try:
        result = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "[Console]::OutputEncoding = "
                "[System.Text.Encoding]::UTF8; "
                "Get-StartApps | Select-Object Name, AppID | "
                "ConvertTo-Json -Compress"
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True
        )

        apps = json.loads(result.stdout)

        if isinstance(apps, dict):
            apps = [apps]

        return {
            normalize(app["Name"]): app["AppID"]
            for app in apps
            if app.get("Name") and app.get("AppID")
        }

    except (subprocess.SubprocessError, ValueError) as e:
        print(f"Application discovery error: {e}")
        return {}


INSTALLED_APPS = get_installed_apps()


def open_app(command):
    command = normalize(command).rstrip(".!?")

    if command in ("open setting", "open settings"):
        print("Opening Windows Settings...")
        os.startfile("ms-settings:")
        return True

    if not command.startswith("open "):
        return False

    app_name = command[5:].strip()
    app_id = INSTALLED_APPS.get(app_name)

    if not app_id:
        return False

    print(f"Opening {app_name}...")
    subprocess.Popen(
        ["explorer.exe", f"shell:AppsFolder\\{app_id}"]
    )
    return True

def close_app(command):
    command = normalize(command).rstrip(".!?")

    if not command.startswith("close "):
        return False

    app_name = command[6:].strip()

    if not app_name:
        return True

    windows = [
        window for window in gw.getAllWindows()
        if window.title.strip()
        and window.visible
    ]

    exact = [
        window for window in windows
        if normalize(window.title) == app_name
    ]

    matches = exact or [
        window for window in windows
        if app_name in normalize(window.title)
    ]

    if len(matches) == 1:
        print(f"Closing {matches[0].title}...")
        matches[0].close()

    elif len(matches) > 1:
        print("Multiple matching windows. Please be more specific.")

    else:
        print(f"No open window found for {app_name}.")

    return True

def minimize_app(command):
    command = normalize(command).rstrip(".!?")

    if not command.startswith("minimize "):
        return False

    app_name = command[9:].strip()

    windows = [
        window for window in gw.getAllWindows()
        if window.title.strip() and window.visible
    ]

    exact = [
        window for window in windows
        if normalize(window.title) == app_name
    ]

    matches = exact or [
        window for window in windows
        if app_name and app_name in normalize(window.title)
    ]

    if len(matches) == 1:
        print(f"Minimizing {matches[0].title}...")
        matches[0].minimize()

    elif len(matches) > 1:
        print("Multiple matching windows. Please be more specific.")

    else:
        print(f"No open window found for {app_name}.")

    return True

def maximize_app(command):
    if not command.lower().startswith("maximize "):
        return False

    app_name = command[len("maximize "):].strip().lower()

    windows = [
        w for w in gw.getAllWindows()
        if w.title and app_name in w.title.lower()
    ]

    if not windows:
        print(f"No window found for {app_name}")
        return True

    if len(windows) > 1:
        print(f"Multiple windows found for {app_name}")
        return True

    window = windows[0]

    try:
        # Bring the application back from the taskbar
        if window.isMinimized:
            window.restore()

        # Maximize the restored window
        if not window.isMaximized:
            window.maximize()

        # Bring it to the foreground
        window.activate()

        print(f"Maximized {app_name}")

    except Exception as e:
        print(f"Error maximizing {app_name}: {e}")

    return True