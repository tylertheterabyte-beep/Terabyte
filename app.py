"""Terabyte - a starter Windows desktop AI assistant powered by Google Gemini."""
from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext

from dotenv import load_dotenv
from google import genai
from google.genai import types

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

load_dotenv()
APP_NAME = "Terabyte"
# Use Google's current stable Gemini Flash model; older 2.5 endpoints are retired.
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()\n# Upgrade any old local 2.5 setting so existing .env files use a supported newer model.\nif MODEL.startswith("gemini-2.5"):\n    MODEL = "gemini-3.8-flash"
SYSTEM_PROMPT = (
    "You are Terabyte, a capable, polite personal AI assistant. "
    "Use clear British English. Be concise, practical, and honest. "
    "Never claim to have performed an action you have not performed."
)


class TerabyteApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("TERABYTE | Personal AI")
        self.root.geometry("900x650")
        self.root.minsize(650, 480)
        self.client = None
        self.history: list[dict[str, str]] = []
        self.voice = None
        if pyttsx3:
            try:
                self.voice = pyttsx3.init()
                self.voice.setProperty("rate", 175)
            except Exception:
                self.voice = None
        self._build_ui()
        self._load_client()

    def _build_ui(self):
        self.root.configure(bg="#0b1020")
        header = tk.Frame(self.root, bg="#111a30", padx=22, pady=16)
        header.pack(fill="x")
        tk.Label(header, text="TERABYTE", fg="#72e6ff", bg="#111a30",
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(header, text="PERSONAL AI SYSTEM  •  WINDOWS",
                 fg="#9aabc7", bg="#111a30", font=("Segoe UI", 9)).pack(anchor="w")

        self.chat = scrolledtext.ScrolledText(
            self.root, wrap=tk.WORD, state="disabled", bg="#0e1729",
            fg="#e8f0ff", insertbackground="white", relief="flat",
            padx=18, pady=16, font=("Segoe UI", 11)
        )
        self.chat.pack(fill="both", expand=True, padx=18, pady=(18, 10))
        self.chat.tag_config("you", foreground="#72e6ff", font=("Segoe UI", 10, "bold"))
        self.chat.tag_config("ai", foreground="#a6f0c6", font=("Segoe UI", 10, "bold"))
        self.chat.tag_config("body", foreground="#e8f0ff")

        bottom = tk.Frame(self.root, bg="#0b1020", padx=18, pady=12)
        bottom.pack(fill="x")
        self.entry = tk.Entry(bottom, bg="#17243b", fg="white",
                              insertbackground="white", relief="flat",
                              font=("Segoe UI", 12))
        self.entry.pack(side="left", fill="x", expand=True, ipady=13, padx=(0, 10))
        self.entry.bind("<Return>", lambda _event: self.send())
        self.send_button = tk.Button(
            bottom, text="SEND", command=self.send, bg="#087f9c",
            fg="white", activebackground="#0aa3c4", relief="flat",
            padx=22, pady=12, font=("Segoe UI", 10, "bold")
        )
        self.send_button.pack(side="right")
        self.status = tk.Label(self.root, text="Initialising…", anchor="w",
                               bg="#111a30", fg="#9aabc7", padx=18, pady=8)
        self.status.pack(fill="x")

        self._append("TERABYTE", "Systems ready. Enter a message to begin.")

    def _load_client(self):
        key = os.getenv("GEMINI_API_KEY")
        if not key or key == "your_gemini_api_key_here":
            self.status.config(text="Gemini API key missing — add it to the .env file.")
            return
        try:
            self.client = genai.Client(api_key=key)
            self.status.config(text=f"Gemini connected • Model: {MODEL}")
        except Exception as exc:
            self.status.config(text=f"Could not initialise Gemini: {exc}")

    def _append(self, speaker: str, text: str):
        self.chat.configure(state="normal")
        self.chat.insert(tk.END, speaker + "\n", "you" if speaker == "YOU" else "ai")
        self.chat.insert(tk.END, text + "\n\n", "body")
        self.chat.configure(state="disabled")
        self.chat.see(tk.END)

    def send(self):
        message = self.entry.get().strip()
        if not message:
            return
        if not self.client:
            messagebox.showwarning(
                "Gemini API key required",
                "Open the .env file, add your Gemini API key after GEMINI_API_KEY=, "
                "save it, then restart Terabyte."
            )
            return
        self.entry.delete(0, tk.END)
        self._append("YOU", message)
        self.history.append({"role": "user", "content": message})
        self.send_button.config(state="disabled", text="…")
        self.status.config(text="Terabyte is thinking…")
        threading.Thread(target=self._ask, daemon=True).start()

    def _ask(self):
        try:
            transcript = "\n\n".join(
                ("User: " if item["role"] == "user" else "Terabyte: ") + item["content"]
                for item in self.history
            )
            response = self.client.models.generate_content(
                model=MODEL,
                contents=transcript,
                config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
            )
            answer = response.text or "I couldn't generate a response."
            self.history.append({"role": "assistant", "content": answer})
            self.root.after(0, self._reply, answer)
        except Exception as exc:
            self.root.after(0, self._reply, f"Gemini connection error: {exc}")

    def _reply(self, answer: str):
        self._append("TERABYTE", answer)
        self.status.config(text="Ready")
        self.send_button.config(state="normal", text="SEND")
        if self.voice:
            threading.Thread(target=self._speak, args=(answer,), daemon=True).start()

    def _speak(self, text: str):
        try:
            self.voice.say(text)
            self.voice.runAndWait()
        except Exception:
            pass


if __name__ == "__main__":
    window = tk.Tk()
    app = TerabyteApp(window)
    window.mainloop()
