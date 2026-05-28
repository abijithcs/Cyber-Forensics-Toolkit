# ai_helper.py
# Shared AI helper for Cyber Forensic Suite (Gemini backend)

import os
import threading
import tkinter as tk
from tkinter import scrolledtext
from dotenv import load_dotenv
import google.generativeai as genai

# === Load API key ===
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found in .env file")

genai.configure(api_key=GEMINI_API_KEY)

# Use a model that exists for your key (from gemini_debug.py output)
MODEL_NAME = "models/gemini-flash-latest"

SYSTEM_INSTRUCTION = (
    "You are a friendly and helpful AI forensic assistant inside the Cyber Forensic Suite. "
    'If the user just says "hai", "hi", or "hello", greet them politely. '
    "You can explain topics in cybersecurity, digital forensics, steganography, chat analysis, "
    "USB artifacts, file integrity, logs, timelines, and data recovery. "
    "Never help with hacking, illegal access, or anything unethical."
)

# Create model once and reuse it
_model = genai.GenerativeModel(
    model_name=MODEL_NAME,
    system_instruction=SYSTEM_INSTRUCTION,
)


def ask_gemini(prompt: str) -> str:
    """
    Simple helper to get an AI response using Gemini.
    Any tool can call: reply = ask_gemini('your question')
    """
    try:
        response = _model.generate_content(prompt)
        if hasattr(response, "text") and response.text:
            return response.text.strip()
        return "⚠️ AI Error: Gemini returned an empty response."
    except Exception as e:
        return f"⚠️ AI Error (Gemini): {e}"


# === Fullscreen AI Chat Window ===

BG_MAIN = "#0a0f1f"
BG_CHAT = "#020617"
FG_TEXT = "#E5E7EB"
ACCENT = "#00ffff"
ACCENT_DARK = "#1e293b"


def open_ai_fullscreen(parent: tk.Misc):
    """
    Open a fullscreen AI chat window.
    Call this from any window: open_ai_fullscreen(root_or_toplevel)
    Press ESC to close.
    """
    win = tk.Toplevel(parent)
    win.title("AI Cyber Forensic Assistant - Fullscreen")
    win.configure(bg=BG_MAIN)
    win.attributes("-fullscreen", True)

    def exit_fs(event=None):
        win.destroy()

    # ESC closes fullscreen
    win.bind("<Escape>", exit_fs)

    # Header
    header = tk.Frame(win, bg=BG_MAIN)
    header.pack(fill="x", padx=20, pady=15)

    tk.Label(
        header,
        text="🧠 AI CYBER FORENSIC ASSISTANT",
        bg=BG_MAIN,
        fg=ACCENT,
        font=("Segoe UI Semibold", 20, "bold")
    ).pack(side="left")

    tk.Button(
        header,
        text="Exit (Esc)",
        command=exit_fs,
        bg=ACCENT,
        fg="#020617",
        relief="flat",
        font=("Segoe UI", 10, "bold")
    ).pack(side="right", padx=10)

    tk.Label(
        win,
        text=(
            "Ask anything about steganography, chat forensics, USB analysis, file integrity, logs, "
            "or general cyber investigation.\nPress Esc to close."
        ),
        bg=BG_MAIN,
        fg="#9CA3AF",
        font=("Segoe UI", 10)
    ).pack(fill="x", padx=20)

    # Chat area
    chat_frame = tk.Frame(win, bg=BG_MAIN)
    chat_frame.pack(fill="both", expand=True, padx=20, pady=10)

    chat_box = scrolledtext.ScrolledText(
        chat_frame,
        wrap=tk.WORD,
        bg=BG_CHAT,
        fg=FG_TEXT,
        insertbackground=FG_TEXT,
        relief="flat",
        font=("Consolas", 10)
    )
    chat_box.pack(fill="both", expand=True)
    chat_box.config(state="normal")
    chat_box.insert(
        "end",
        "AI: Hello! I'm your forensic assistant.\n"
        "Ask me about steganography, chat analysis, USB artifacts, file integrity, logs, or data recovery.\n\n"
    )
    chat_box.config(state="disabled")

    # Input area
    input_frame = tk.Frame(win, bg=BG_MAIN)
    input_frame.pack(fill="x", padx=20, pady=(0, 20))

    entry = tk.Entry(
        input_frame,
        bg=ACCENT_DARK,
        fg=FG_TEXT,
        insertbackground=FG_TEXT,
        relief="flat",
        font=("Segoe UI", 11)
    )
    entry.pack(side="left", fill="x", expand=True, ipady=6)

    def append(prefix, text):
        chat_box.config(state="normal")
        chat_box.insert("end", f"{prefix}: {text}\n")
        chat_box.see("end")
        chat_box.config(state="disabled")

    def send():
        query = entry.get().strip()
        if not query:
            return
        entry.delete(0, "end")
        append("You", query)
        append("AI", "Thinking...")

        def worker():
            reply = ask_gemini(query)
            win.after(0, lambda: replace_thinking(reply))

        def replace_thinking(reply_text):
            chat_box.config(state="normal")
            content = chat_box.get("1.0", "end")
            marker = "AI: Thinking...\n"
            if marker in content:
                content = content.replace(marker, f"AI: {reply_text}\n", 1)
                chat_box.delete("1.0", "end")
                chat_box.insert("end", content)
            else:
                chat_box.insert("end", f"AI: {reply_text}\n")
            chat_box.see("end")
            chat_box.config(state="disabled")

        threading.Thread(target=worker, daemon=True).start()

    tk.Button(
        input_frame,
        text="Send",
        command=send,
        bg=ACCENT,
        fg="#020617",
        relief="flat",
        font=("Segoe UI Semibold", 10),
        width=10
    ).pack(side="left", padx=10)

    entry.bind("<Return>", lambda e: send())
    entry.focus_set()

    win.transient(parent)
    win.grab_set()
