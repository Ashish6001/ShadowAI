"""Launch the ShadowAI desktop app."""
import tkinter as tk
from shadowai.app import ShadowAIApp

if __name__ == "__main__":
    ShadowAIApp(tk.Tk()).run()
