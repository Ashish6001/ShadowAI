"""Tkinter interface and event handling for ShadowAI."""
import queue
import threading
import tkinter as tk
from tkinter import scrolledtext, ttk

from .assistant import Assistant
from .commands import local_command, wants_camera
from .config import APP_TITLE, WEBSITES
from .vision import inspect_camera
from .voice import Voice


class ShadowAIApp:
    def __init__(self, root):
        self.root = root
        root.title(APP_TITLE)
        root.geometry("900x620")
        root.minsize(680, 480)
        root.configure(bg="#10131a")

        self.assistant = Assistant()
        self.events = queue.Queue()
        self.busy = False
        self.voice_active = False
        self.voice = Voice(
            on_result=lambda text: self.events.put(("transcript", text)),
            on_error=lambda error: self.events.put(("voice_error", error)),
        )

        self._style()
        self._layout()
        root.protocol("WM_DELETE_WINDOW", self._close)
        root.after(100, self._process_events)

    def _style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#10131a")
        style.configure("TLabel", background="#10131a", foreground="#e8edf5")
        style.configure("TButton", padding=8)
        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 19, "bold"),
            foreground="#8ab4ff",
        )
        style.configure("Hint.TLabel", foreground="#9aa7b8")

    def _layout(self):
        shell = ttk.Frame(self.root, padding=18)
        shell.pack(fill="both", expand=True)

        ttk.Label(shell, text="ShadowAI", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            shell,
            text="Type, speak continuously, or ask me to scan one camera frame.",
            style="Hint.TLabel",
        ).pack(anchor="w", pady=(2, 12))

        body = ttk.Frame(shell)
        body.pack(fill="both", expand=True)

        side = ttk.Frame(body, padding=(0, 0, 14, 0))
        side.pack(side="left", fill="y")
        ttk.Label(side, text="QUICK LINKS", style="Hint.TLabel").pack(
            anchor="w", pady=(4, 7)
        )
        for name, url in WEBSITES.items():
            ttk.Button(
                side,
                text=name,
                command=lambda target=url: self._open_site(target),
            ).pack(fill="x", pady=3)

        ttk.Separator(side).pack(fill="x", pady=10)
        ttk.Button(
            side, text="Scan camera", command=self._start_camera_scan
        ).pack(fill="x", pady=3)
        ttk.Button(side, text="Export chat", command=self._export).pack(
            fill="x", pady=3
        )
        ttk.Button(side, text="Clear chat", command=self._clear).pack(
            fill="x", pady=3
        )

        content = ttk.Frame(body)
        content.pack(side="left", fill="both", expand=True)
        self.chat = scrolledtext.ScrolledText(
            content,
            wrap="word",
            state="disabled",
            bg="#171c26",
            fg="#e8edf5",
            insertbackground="white",
            font=("Segoe UI", 10),
            relief="flat",
            padx=12,
            pady=10,
        )
        self.chat.pack(fill="both", expand=True)
        for tag, color in (
            ("user", "#8ab4ff"),
            ("assistant", "#d8e2f0"),
            ("system", "#f6c177"),
        ):
            self.chat.tag_config(tag, foreground=color, spacing1=8)

        self._add("ShadowAI", "Ready. Type help to see quick commands.", "system")
        self.status = ttk.Label(shell, text="Ready", style="Hint.TLabel")
        self.status.pack(anchor="w", pady=(8, 3))

        row = ttk.Frame(shell)
        row.pack(fill="x")
        self.entry = ttk.Entry(row)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda _event: self._submit())
        ttk.Button(row, text="Send", command=self._submit).pack(
            side="left", padx=(7, 0)
        )
        self.voice_button = ttk.Button(
            row, text="Start voice", command=self._toggle_voice
        )
        self.voice_button.pack(side="left", padx=(7, 0))

    def _add(self, who, text, tag):
        self.chat.configure(state="normal")
        self.chat.insert("end", f"{who}: {text}\n\n", tag)
        self.chat.configure(state="disabled")
        self.chat.see("end")

    def _submit(self):
        if self.busy:
            return
        text = self.entry.get().strip()
        if not text:
            return

        if self.voice_active:
            self.voice.pause()
        self.entry.delete(0, "end")
        self._add("You", text, "user")

        if text.lower() in {"clear", "clear chat", "reset"}:
            self._clear()
            self._resume_voice()
            return

        command = local_command(text)
        if command:
            self._add("ShadowAI", command, "assistant")
            self._speak(command)
            return

        if wants_camera(text):
            self._start_camera_scan()
            return

        self._ask_async(text)

    def _ask_async(self, text):
        self._set_busy("Thinking…")
        threading.Thread(target=self._ask, args=(text,), daemon=True).start()

    def _ask(self, text):
        try:
            self.events.put(("answer", self.assistant.reply(text)))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def _start_camera_scan(self):
        if self.busy:
            return
        if self.voice_active:
            self.voice.pause()
        self._set_busy("Capturing one frame and checking locally…")
        threading.Thread(target=self._camera_work, daemon=True).start()

    def _camera_work(self):
        try:
            self.events.put(("answer", inspect_camera()))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def _toggle_voice(self):
        if self.voice_active:
            self.voice.stop()
            self.voice_active = False
            self.voice_button.configure(text="Start voice")
            self._set_busy(None)
            self._add("ShadowAI", "Continuous voice mode stopped.", "system")
            return

        self.voice_active = True
        self.voice_button.configure(text="Stop voice")
        self._set_busy("Voice mode on — listening. Say a phrase when ready.")
        self._add(
            "ShadowAI",
            "Voice mode is on. Speak naturally; press Stop voice when finished.",
            "system",
        )
        self.voice.start()

    def _process_events(self):
        try:
            while True:
                kind, value = self.events.get_nowait()

                if kind == "transcript":
                    self._set_busy(None)
                    self.entry.delete(0, "end")
                    self.entry.insert(0, value)
                    self._add("You", value, "user")

                    if value.lower() in {"clear", "clear chat", "reset"}:
                        self._clear()
                        self._resume_voice()
                        continue

                    if wants_camera(value):
                        self._start_camera_scan()
                        continue

                    command = local_command(value)
                    if command:
                        self._add("ShadowAI", command, "assistant")
                        self._speak(command)
                    else:
                        self._ask_async(value)

                elif kind in {"answer", "error"}:
                    self._set_busy(None)
                    tag = "assistant" if kind == "answer" else "system"
                    self._add("ShadowAI", value, tag)
                    self._speak(value)

                elif kind == "speech_done":
                    self._resume_voice()

                elif kind == "voice_error":
                    self.voice_active = False
                    self.voice_button.configure(text="Start voice")
                    self._set_busy(None)
                    self._add("ShadowAI", f"Voice input stopped: {value}", "system")

        except queue.Empty:
            pass

        self.root.after(100, self._process_events)

    def _speak(self, text):
        if self.voice_active:
            self.voice.pause()
            self.voice.speak(
                text,
                on_finished=lambda: self.events.put(("speech_done", None)),
            )
        else:
            Voice.speak(text)

    def _resume_voice(self):
        if self.voice_active:
            self.voice.resume()
            self._set_busy("Voice mode on — listening.")

    def _set_busy(self, text):
        self.busy = bool(text) and not text.startswith("Voice mode on")
        if text is None:
            text = "Voice mode on — listening." if self.voice_active else "Ready"
        self.status.configure(text=text)

    def _open_site(self, url):
        import webbrowser
        webbrowser.open(url)

    def _export(self):
        path = self.assistant.export()
        self._add("ShadowAI", f"Conversation saved to {path}", "system")

    def _clear(self):
        self.assistant.reset()
        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")
        self._add("ShadowAI", "Conversation cleared.", "system")

    def _close(self):
        self.voice.stop()
        self.root.destroy()

    def run(self):
        self.root.mainloop()
