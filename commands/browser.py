import re
import webbrowser
from urllib.parse import urlparse, quote_plus
from ddgs import DDGS


def find_website(name):
    try:
        results = DDGS().text(
            f"{name} official website",
            max_results=5
        )

        keyword = re.sub(r"[^a-z0-9]", "", name.lower())

        for result in results:
            url = result.get("href", "")
            host = urlparse(url).hostname or ""
            domain = host.lower().removeprefix("www.")

            if not url.startswith(("https://", "http://")):
                continue

            if keyword and keyword == domain.split(".")[0]:
                return url

    except Exception as error:
        print("Website lookup failed:", error)

    return None


def open_website(query):
    name = re.sub(
        r"^(open|launch|visit|go to)\s+",
        "",
        query.lower().strip()
    )

    name = re.sub(r"\s+website$", "", name).strip()

    if re.fullmatch(r"([a-z0-9-]+\.)+[a-z]{2,}", name):
        webbrowser.open("https://" + name)
        return True

    url = find_website(name)

    if url:
        print(f"Opening website: {url}")
        webbrowser.open(url)
        return True

    return False


def google_search(query):
    webbrowser.open(
        "https://www.google.com/search?q=" + quote_plus(query)
    )
    
def split_search_command(query):

    query = query.strip().rstrip(".,!?")

    patterns = [
        r"(?:open|launch|visit|go to)\s+(.+?)\s+and\s+search(?:\s+for)?\s+(.+)",
        r"(?:open|launch|visit|go to)\s+(.+?)\s+and\s+look\s+up\s+(.+)",
        r"(?:open|launch|visit|go to)\s+(.+?)\s+and\s+find\s+(.+)"
    ]

    for pattern in patterns:

        match = re.fullmatch(
            pattern,
            query,
            re.IGNORECASE
        )

        if match:
            website = match.group(1).strip()
            search_term = match.group(2).strip().rstrip(".,!?")

            return website, search_term

    return None, None

def search_website(website, search_term):
    name = website.lower().strip()
    search_term = search_term.strip().rstrip(".,!?")
    term = quote_plus(search_term)

    if name in ["google", "google chrome", "chrome"]:
        google_search(search_term)
        return

    elif name == "amazon":
        search_url = f"https://www.amazon.in/s?k={term}"

    elif name == "flipkart":
        search_url = f"https://www.flipkart.com/search?q={term}"

    elif name == "youtube":
        search_url = (
            f"https://www.youtube.com/results?search_query={term}"
        )

    else:
        url = find_website(website)

        if not url:
            google_search(f"{website} {search_term}")
            return

        host = urlparse(url).hostname or ""
        search_url = (
            "https://www.google.com/search?q="
            + quote_plus(f"site:{host} {search_term}")
        )

    print(f"Searching {website} for {search_term}")
    webbrowser.open(search_url)