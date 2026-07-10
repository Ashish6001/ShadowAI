import speech_recognition as sr
import webbrowser
import os
import datetime
import random
import pyttsx3

from groq import Groq
from config import apikey

# ---------------- GROQ ---------------- #

client = Groq(api_key=apikey)

# ---------------- SPEECH ---------------- #

engine = pyttsx3.init("sapi5")

voices = engine.getProperty("voices")

for i, voice in enumerate(voices):
    print(f"Voice {i}: {voice.name}")

if len(voices) > 1:
    engine.setProperty("voice", voices[1].id)
else:
    engine.setProperty("voice", voices[0].id)

engine.setProperty("rate", 180)
engine.setProperty("volume", 1.0)

# ---------------- MEMORY ---------------- #

chat_history = [
    {
        "role": "system",
        "content": "You are Shadow, a smart personal AI assistant created by Ashish. Keep responses concise and helpful."
    }
]

# ---------------- SPEAK ---------------- #

def say(text):
    try:

        text = str(text)

        print(f"\nShadow: {text}\n")

        engine.stop()
        engine.say(text)
        engine.runAndWait()

        print("Speech completed")

    except Exception as e:

        print("Speech Error:", e)

# ---------------- CHAT ---------------- #

def chat(query):
    try:

        chat_history.append(
            {
                "role": "user",
                "content": query
            }
        )

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=chat_history,
            temperature=0.7,
            max_tokens=500
        )

        answer = response.choices[0].message.content

        print("\nRESPONSE:")
        print(answer)

        chat_history.append(
            {
                "role": "assistant",
                "content": answer
            }
        )

        say(answer)

        return answer

    except Exception as e:

        print("CHAT ERROR:", e)

        say("Sorry sir, something went wrong.")

# ---------------- AI FILE GENERATOR ---------------- #

def ai(prompt):

    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        answer = response.choices[0].message.content

        if not os.path.exists("Shadow_AI"):
            os.mkdir("Shadow_AI")

        filename = f"Shadow_AI/output_{random.randint(1000,9999)}.txt"

        with open(filename, "w", encoding="utf-8") as f:
            f.write(answer)

        say("Response saved successfully.")

    except Exception as e:

        print("AI ERROR:", e)

        say("Unable to generate AI response.")

# ---------------- LISTEN ---------------- #

def takeCommand():

    r = sr.Recognizer()

    try:

        with sr.Microphone() as source:

            print("\nListening...\n")

            r.pause_threshold = 1

            audio = r.listen(source)

        print("Recognizing...")

        query = r.recognize_google(
            audio,
            language="en-IN"
        )

        print(f"User said: {query}")

        return query

    except Exception as e:

        print("MIC ERROR:", e)

        return ""

# ---------------- MAIN ---------------- #

if __name__ == "__main__":

    say("Greetings master. I am Shadow. How can I help you today?")

    while True:

        query = takeCommand()

        if query == "":
            continue

        query = query.lower()

        # ---------------- OPEN YOUTUBE ---------------- #

        if "open youtube" in query:

            say("Opening YouTube")

            webbrowser.open("https://www.youtube.com")

        # ---------------- OPEN GOOGLE ---------------- #

        elif "open google" in query:

            say("Opening Google")

            webbrowser.open("https://www.google.com")

        # ---------------- OPEN WIKIPEDIA ---------------- #

        elif "open wikipedia" in query:

            say("Opening Wikipedia")

            webbrowser.open("https://www.wikipedia.org")

        # ---------------- OPEN CHATGPT ---------------- #

        elif "open chat gpt" in query:

            say("Opening Chat GPT")

            webbrowser.open("https://chatgpt.com")

        # ---------------- TIME ---------------- #

        elif "time" in query:

            current_time = datetime.datetime.now().strftime("%I:%M %p")

            say(f"The time is {current_time}")

        # ---------------- TEST VOICE ---------------- #

        elif "test voice" in query:

            say("This is a voice test. Shadow is speaking correctly.")

        # ---------------- AI FILE ---------------- #

        elif "using artificial intelligence" in query:

            ai(query)

        # ---------------- RESET CHAT ---------------- #

        elif "reset chat" in query:

            chat_history.clear()

            chat_history.append(
                {
                    "role": "system",
                    "content": "You are Shadow, a smart personal AI assistant created by Ashish."
                }
            )

            say("Chat history cleared.")

        # ---------------- EXIT ---------------- #

        elif "shadow quit" in query or "quit" in query:

            say("Goodbye master.")

            break

        # ---------------- NORMAL CHAT ---------------- #

        else:

            chat(query)