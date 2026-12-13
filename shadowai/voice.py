"""Continuous speech input and asynchronous speech output."""
import threading
import time

import pyttsx3
import speech_recognition as sr


class Voice:
    """Run a controllable microphone loop and speak responses without blocking Tk."""

    def __init__(self, on_result, on_error):
        self.on_result = on_result
        self.on_error = on_error
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._thread = None

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    def start(self):
        if self.running:
            return
        self._stop_event.clear()
        self._pause_event.clear()
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        self._pause_event.clear()

    def pause(self):
        self._pause_event.set()

    def resume(self):
        if not self._stop_event.is_set():
            self._pause_event.clear()

    def _listen_loop(self):
        recognizer = sr.Recognizer()
        recognizer.pause_threshold = 1.2
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                while not self._stop_event.is_set():
                    if self._pause_event.is_set():
                        time.sleep(0.1)
                        continue

                    try:
                        audio = recognizer.listen(
                            source,
                            timeout=1,
                            phrase_time_limit=60,
                        )
                    except sr.WaitTimeoutError:
                        continue

                    try:
                        transcript = recognizer.recognize_google(
                            audio, language="en-IN"
                        )
                    except sr.UnknownValueError:
                        continue

                    self.pause()
                    self.on_result(transcript)
        except Exception as exc:
            if not self._stop_event.is_set():
                self.on_error(str(exc))

    @staticmethod
    def speak(text, on_finished=None):
        def work():
            try:
                engine = pyttsx3.init("sapi5")
                engine.say(text)
                engine.runAndWait()
            except Exception:
                pass
            finally:
                if on_finished:
                    on_finished()

        threading.Thread(target=work, daemon=True).start()
