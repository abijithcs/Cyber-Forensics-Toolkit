# ai_chat_tool.py
# Cyber Forensic Suite - AI Chat Tool (Gemini backend, cyber theme)

import os
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from dotenv import load_dotenv
import google.generativeai as genai

# ==============================
#  CONFIG: GEMINI BACKEND
# ==============================
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    # Show a clear popup instead of crashing silently
    raise RuntimeError("GEMINI_API_KEY not found in .env. Please add it.")

genai.configure(api_key=API_KEY)

# You can change this model name later once your Gemini setup is stable
# Try "gemini-pro" or whatever works for your account.
MODEL_NAME = "gemini-pro"

SYSTEM_PROMPT = """
You are an AI Cyber Forensic Assistant inside a suite called "Cyber Forensic Suite".

You MUST:
- Be technically accurate but explain in clear, simple language.
- Focus ONLY on legal, ethical digital forensics and cyber investigation.
- Always be helpful to a student / investigator.

Topics you can help with:
- Image forensics (EXIF, metadata, basic steganography theory)
- File forensics (hashing, integrity checking, headers, signatures)
- USB forensics (artefacts, VID/PID concepts, basic timelines)
- Chat forensics (WhatsApp, Telegram exports, grooming, fraud patterns)
- Timeline reconstruction
- Log forensics
- Chain of custody and evidence handling
- Disk forensics (file systems, deleted files at a high level)
- Network forensics (PCAP basics, Wireshark interpretation, simple anomalies)

STRICT RULES:
1. NEVER explain hacking, exploiting, password cracking, illegal tracking, or unauthorised access.
2. NEVER invent evidence. If data is missing, say:
   "Not enough evidence. These are only hypotheses."
3. Prefer bullet points and short sections for answers.
"""

# ==============================
#  BACKEND: GEMINI CALL
# ==============================

def make_model():
    """Create a Gemini model with system instructions."""
    return genai.GenerativeModel(
        model_name=MODEL_NAME,
        system_instruction=SYSTEM_PROMPT,
    )

def call_gemini(history, user_message: str) -> str:
    """
    Call Gemini like a chat model.
    history: list of {"role": "user"/"assistant", "content": str}
    """
    try:
        model = make_model()
    except Exception as e:
        return f"⚠️ Gemini init error: {e}"

    contents = []
    for msg in history:
        role = msg["role"]
        text = msg["content"]
        if role == "user":
            contents.append({"role": "user", "parts": [text]})
        elif role == "assistant":
            contents.append({"role": "model", "parts": [text]})

    contents.append({"role": "user", "parts": [user_message]})

    try:
        response = model.generate_content(contents)
        if hasattr(response, "text") and response.text:
            return response.text
        return "⚠️ Gemini returned an empty response."
    except Exception as e:
        return f"⚠️ Gemini Error: {e}"

# ==============================
#  GUI: CYBER THEME CHAT WINDOW
# ==============================

BG_MAIN = "#020617"      # very dark navy (matches your dashboard)
BG_PANEL = "#020617"
BG_CHAT = "#020617"
FG_TEXT = "#E5E7EB"      # light gray
ACCENT = "#06B6D4"       # cyan
ACCENT_DARK = "#0f172a"

class AICyberChatApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Cyber Forensic Suite - AI Chat")
        self.root.configure(bg=BG_MAIN)
        self.root.geometry("900x600")

        # history for context
        self.history = []

        # ------------- Top Header -------------
        header_frame = tk.Frame(self.root, bg=BG_MAIN)
        header_frame.pack(fill="x", padx=20, pady=(15, 5))

        title_label = tk.Label(
            header_frame,
            text="AI CYBER FORENSIC CHAT",
            bg=BG_MAIN,
            fg=ACCENT,
            font=("Segoe UI Semibold", 20, "bold")
        )
        title_label.pack(anchor="w")

        subtitle_label = tk.Label(
            header_frame,
            text="Ask forensic, security or investigation questions. "
                 "AI will not assist with hacking or illegal actions.",
            bg=BG_MAIN,
            fg="#9CA3AF",
            font=("Segoe UI", 10)
        )
        subtitle_label.pack(anchor="w", pady=(4, 0))

        # ------------- Chat Area -------------
        chat_frame = tk.Frame(self.root, bg=BG_MAIN)
        chat_frame.pack(fill="both", expand=True, padx=20, pady=(10, 5))

        self.chat_box = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            bg=BG_CHAT,
            fg=FG_TEXT,
            insertbackground=FG_TEXT,
            relief="flat",
            font=("Consolas", 10)
        )
        self.chat_box.pack(fill="both", expand=True)
        self.chat_box.config(state=tk.DISABLED)

        # ------------- Input Area -------------
        input_frame = tk.Frame(self.root, bg=BG_MAIN)
        input_frame.pack(fill="x", padx=20, pady=(5, 15))

        self.input_entry = tk.Entry(
            input_frame,
            bg=ACCENT_DARK,
            fg=FG_TEXT,
            insertbackground=FG_TEXT,
            relief="flat",
            font=("Segoe UI", 10)
        )
        self.input_entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.input_entry.bind("<Return>", self.on_send)

        send_btn = tk.Button(
            input_frame,
            text="Send",
            bg=ACCENT,
            fg="#020617",
            activebackground="#22D3EE",
            activeforeground="#020617",
            relief="flat",
            font=("Segoe UI Semibold", 10),
            command=self.on_send
        )
        send_btn.pack(side="left", padx=8, ipadx=10, ipady=4)

        clear_btn = tk.Button(
            input_frame,
            text="Clear",
            bg=ACCENT_DARK,
            fg=FG_TEXT,
            activebackground="#1f2937",
            activeforeground=FG_TEXT,
            relief="flat",
            font=("Segoe UI", 9),
            command=self.clear_chat
        )
        clear_btn.pack(side="left", padx=4, ipadx=6, ipady=3)

        # ------------- Footer -------------
        footer = tk.Label(
            self.root,
            text="Developed by Abijith C S | AI-Powered Cyber Forensic Suite",
            bg=BG_MAIN,
            fg="#6B7280",
            font=("Segoe UI", 8)
        )
        footer.pack(side="bottom", pady=(0, 5))

        # Welcome text
        self._append("SYSTEM",
                     "Welcome to the AI Cyber Forensic Chat.\n"
                     "You can ask about forensics, logs, timelines, steganography theory, etc.\n\n")

    # --------- Text helpers ---------
    def _append(self, who: str, text: str):
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.insert(tk.END, f"{who}: {text}\n")
        self.chat_box.see(tk.END)
        self.chat_box.config(state=tk.DISABLED)

    def clear_chat(self):
        self.history = []
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.delete("1.0", tk.END)
        self.chat_box.config(state=tk.DISABLED)
        self._append("SYSTEM", "Chat cleared.\n")

    # --------- Send handling ---------
    def on_send(self, event=None):
        user_text = self.input_entry.get().strip()
        if not user_text:
            return
        self.input_entry.delete(0, tk.END)

        self._append("You", user_text)
        self._append("AI", "Thinking...")

        # non-blocking AI call
        threading.Thread(
            target=self._run_ai,
            args=(user_text,),
            daemon=True
        ).start()

    def _run_ai(self, user_text: str):
        answer = call_gemini(self.history, user_text)

        # update history first
        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": answer})

        # update UI on main thread
        self.root.after(0, lambda: self._replace_last_ai(answer))

    def _replace_last_ai(self, answer: str):
        # replace last "AI: Thinking..." with real answer
        self.chat_box.config(state=tk.NORMAL)
        content = self.chat_box.get("1.0", tk.END)
        marker = "AI: Thinking...\n"

        if marker in content:
            content = content.replace(marker, f"AI: {answer}\n", 1)
            self.chat_box.delete("1.0", tk.END)
            self.chat_box.insert(tk.END, content)
        else:
            self.chat_box.insert(tk.END, f"AI: {answer}\n")

        self.chat_box.see(tk.END)
        self.chat_box.config(state=tk.DISABLED)


# ==============================
#  ENTRY POINT
# ==============================
if __name__ == "__main__":
    root = tk.Tk()
    app = AICyberChatApp(root)
    root.mainloop()
