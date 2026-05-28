# super_ai_app.py
# GUI App: AI Super Forensic Chat using Google Gemini + Tkinter

import os
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, Toplevel
from dotenv import load_dotenv
import google.generativeai as genai

# -----------------------------
# LOAD GEMINI API KEY
# -----------------------------
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("Error: GEMINI_API_KEY not found. Add it to your .env file!")

genai.configure(api_key=API_KEY)

# -----------------------------
# CHOOSE MODEL (EDIT THIS IF NEEDED)
# Try a default; if it errors, we will show it in the chat.
# Common values: "gemini-pro", "gemini-1.5-flash", "models/gemini-pro"
# -----------------------------
MODEL_NAME = "gemini-pro"  # you can change this string after you know which model works


SYSTEM_PROMPT = """
You are a cyber forensics expert assistant inside a tool called AI CyberSuite.

You MUST:
- Be technically accurate but explain in simple, clear language.
- Focus ONLY on legal, ethical digital forensics and investigation.

Topics you handle:
- Image forensics (EXIF, steganography, manipulation detection)
- File forensics (hashing, integrity, signatures, metadata)
- USB forensics (registry artifacts, VID/PID, timelines)
- Chat forensics (WhatsApp/Telegram exports, chat grooming, fraud)
- Timeline reconstruction
- Log forensics (system logs, auth logs, application logs)
- Chain of custody & evidence handling
- Disk forensics (deleted files, partitions, file systems)
- Network forensics (PCAP, Wireshark, Zeek)

STRICT RULES:
1. NEVER explain hacking, exploiting, password cracking, or illegal access.
2. NEVER invent evidence that is not provided.
3. If evidence is insufficient, say:
   "Not enough evidence. These are only hypotheses."
4. Structure forensic answers as:
   - Overview
   - Key Observations
   - Possible Interpretations
   - Red Flags
   - Recommended Next Steps
"""

# -----------------------------
# BACKEND: GEMINI CALLS
# -----------------------------
def make_model():
    """
    Create a Gemini GenerativeModel instance with system instructions.
    """
    # We try both bare and "models/..." prefix depending on what works.
    # If MODEL_NAME already includes "models/", we use as-is.
    model_id = MODEL_NAME
    return genai.GenerativeModel(
        model_name=model_id,
        system_instruction=SYSTEM_PROMPT,
    )


def call_gemini_chat(history, user_message):
    """
    Call Gemini in a chat-like way.
    history: list of {role: "user"/"assistant", content: "..."}
    user_message: current user input
    Returns a string (answer or error).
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


# -----------------------------
# GUI APP CLASS
# -----------------------------
class SuperAICyberSuiteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI CyberSuite - Super Forensic Chat (Gemini)")
        self.root.geometry("800x600")

        # Conversation history for context
        self.history = []

        # --- UI Layout ---
        # Conversation area
        self.chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, state=tk.DISABLED)
        self.chat_box.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Input frame
        input_frame = tk.Frame(root)
        input_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        self.input_entry = tk.Entry(input_frame)
        self.input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.input_entry.bind("<Return>", self.on_send)

        send_button = tk.Button(input_frame, text="Send", command=self.on_send)
        send_button.pack(side=tk.LEFT, padx=5)

        case_button = tk.Button(input_frame, text="Case Mode", command=self.open_case_window)
        case_button.pack(side=tk.LEFT, padx=5)

        clear_button = tk.Button(input_frame, text="Clear", command=self.clear_chat)
        clear_button.pack(side=tk.LEFT, padx=5)

        exit_button = tk.Button(input_frame, text="Exit", command=self.root.quit)
        exit_button.pack(side=tk.LEFT, padx=5)

        # Initial welcome text
        self.append_text("SYSTEM", "Welcome to AI CyberSuite - Super Forensic Chat (Gemini).\n")
        self.append_text("SYSTEM",
                         "Type a message below.\n"
                         "Use 'Case Mode' to paste logs/evidence for deeper analysis.\n\n")

    # --- Helper to append text to chat box ---
    def append_text(self, speaker, text):
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.insert(tk.END, f"{speaker}: {text}\n")
        self.chat_box.see(tk.END)
        self.chat_box.config(state=tk.DISABLED)

    # --- Clear chat and history ---
    def clear_chat(self):
        self.history = []
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.delete("1.0", tk.END)
        self.chat_box.config(state=tk.DISABLED)
        self.append_text("SYSTEM", "Chat cleared.\n")

    # --- Normal chat send ---
    def on_send(self, event=None):
        user_text = self.input_entry.get().strip()
        if not user_text:
            return
        self.input_entry.delete(0, tk.END)

        self.append_text("You", user_text)
        self.append_text("AI", "Thinking (Gemini)...")

        # Run the API call in a separate thread so GUI does not freeze
        threading.Thread(target=self.handle_chat_response, args=(user_text,), daemon=True).start()

    def handle_chat_response(self, user_text):
        # Call Gemini
        answer = call_gemini_chat(self.history, user_text)

        # Update history
        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": answer})

        # Update GUI in main thread
        self.root.after(0, lambda: self.replace_last_ai_message(answer))

    def replace_last_ai_message(self, answer):
        # Replace the last "AI: Thinking..." line with the actual answer
        self.chat_box.config(state=tk.NORMAL)
        content = self.chat_box.get("1.0", tk.END)

        marker = "AI: Thinking (Gemini)...\n"
        if marker in content:
            content = content.replace(marker, f"AI: {answer}\n", 1)
            self.chat_box.delete("1.0", tk.END)
            self.chat_box.insert(tk.END, content)
        else:
            # Just append if not found
            self.chat_box.insert(tk.END, f"AI: {answer}\n")

        self.chat_box.see(tk.END)
        self.chat_box.config(state=tk.DISABLED)

    # --- Case Mode (popup window) ---
    def open_case_window(self):
        case_win = Toplevel(self.root)
        case_win.title("Case Mode - Evidence Analysis")
        case_win.geometry("700x500")

        tk.Label(case_win, text="Paste Evidence / Logs:").pack(anchor="w", padx=10, pady=(10, 0))
        evidence_text = scrolledtext.ScrolledText(case_win, wrap=tk.WORD, height=10)
        evidence_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        tk.Label(case_win, text="Forensic Question:").pack(anchor="w", padx=10, pady=(10, 0))
        question_entry = tk.Entry(case_win)
        question_entry.pack(fill=tk.X, padx=10, pady=(0, 10))

        def run_case_analysis():
            evidence = evidence_text.get("1.0", tk.END).strip()
            question = question_entry.get().strip()

            if not evidence:
                messagebox.showwarning("No Evidence", "Please paste some evidence/logs.")
                return
            if not question:
                messagebox.showwarning("No Question", "Please type a forensic question.")
                return

            case_win.destroy()

            combined = f"[CASE EVIDENCE]\n{evidence}\n\n[INVESTIGATOR QUESTION]\n{question}"
            self.append_text("You (CASE)", f"{question}\n\n[Evidence length: {len(evidence)} chars]")
            self.append_text("AI", "Thinking (Gemini - Case Analysis)...")

            threading.Thread(target=self.handle_case_response, args=(combined,), daemon=True).start()

        tk.Button(case_win, text="Analyze Case", command=run_case_analysis).pack(pady=10)

    def handle_case_response(self, combined_text):
        answer = call_gemini_chat(self.history, combined_text)

        # Update history
        self.history.append({"role": "user", "content": combined_text})
        self.history.append({"role": "assistant", "content": answer})

        self.root.after(0, lambda: self.replace_last_ai_message(answer))


# -----------------------------
# MAIN ENTRY POINT
# -----------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = SuperAICyberSuiteApp(root)
    root.mainloop()
