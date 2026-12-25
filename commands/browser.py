import webbrowser

WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "github": "https://www.github.com",
    "linkedin": "https://www.linkedin.com",
    "instagram": "https://www.instagram.com"
}


def open_website(command):
    command = command.lower().strip()

    for name, url in WEBSITES.items():
        if f"open {name}" in command:
            print(f"Opening {name}...")
            webbrowser.open(url)
            return True

    return False