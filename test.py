import pyttsx3

engine = pyttsx3.init("sapi5")

engine.say("First message")
engine.runAndWait()

engine.say("Second message")
engine.runAndWait()

engine.say("Third message")
engine.runAndWait()