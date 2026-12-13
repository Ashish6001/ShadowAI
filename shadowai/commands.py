import re
import webbrowser
from datetime import datetime
from .config import WEBSITES

CAMERA_PHRASES = ("scan camera", "use camera", "what can you see", "look around",
                  "how many people", "how many things", "count the people",
                  "count objects", "what is in front of me")

def wants_camera(text):
    value = text.lower()
    return any(phrase in value for phrase in CAMERA_PHRASES)

def local_command(text):
    value = text.strip().lower()
    if value in {"help", "commands"}:
        return "Try: 'what time is it', 'open YouTube', 'export conversation', or 'scan camera'."
    if re.search(r"\btime\b", value):
        return f"It is {datetime.now().astimezone():%I:%M %p}."
    if value.startswith("open "):
        requested = value[5:].strip()
        for name, url in WEBSITES.items():
            if requested == name.lower():
                webbrowser.open(url)
                return f"Opening {name}."
    return None
