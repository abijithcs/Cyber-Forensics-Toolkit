import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import threading
import usb_tool
import os
import sys

from ai_helper import ask_gemini, open_ai_fullscreen  # NEW IMPORT


# === Function to open other forensic tools ===
def open_tool(script):
    try:
        subprocess.Popen([sys.executable, script])
    except Exception as e:
        messagebox.showerror("Error", f"Failed to open {script}\n\n{e}")


# === Function to open the built-in AI Chat window (SMALL WINDOW) ===
def open_ai_chat(parent):
    chat_window = tk.Toplevel(parent)
    chat_window.title("🤖 AI Chat - Forensic Assistant")
    chat_window.geometry("550x500")
    chat_window.config(bg="#0F111A")

    tk.Label(
        chat_window,
        text="🧠 CYBER AI FORENSIC CHAT ASSISTANT",
        font=("Segoe UI", 14, "bold"),
        fg="#00FFC6",
        bg="#0F111A"
    ).pack(pady=10)

    chat_box = scrolledtext.ScrolledText(
        chat_window,
        wrap=tk.WORD,
        width=60,
        height=18,
        font=("Consolas", 10),
        bg="#1A1C25",
        fg="white",
        insertbackground="#00FFC6"
    )
    chat_box.pack(padx=10, pady=10)
    chat_box.insert(
        tk.END,
        "AI: Hello! I'm your forensic assistant.\n"
        "Ask me about steganography, chat analysis, or evidence recovery.\n\n"
    )
    chat_box.config(state="disabled")

    entry_frame = tk.Frame(chat_window, bg="#0F111A")
    entry_frame.pack(fill="x", pady=5, padx=10)

    user_input = tk.Entry(
        entry_frame,
        font=("Consolas", 10),
        bg="#1A1C25",
        fg="white",
        insertbackground="#00FFC6",
        width=35
    )
    user_input.pack(side="left", padx=(0, 10), pady=5, ipady=4)

    def send_message():
        query = user_input.get().strip()
        if not query:
            return

        chat_box.config(state="normal")
        chat_box.insert(tk.END, f"You: {query}\n")
        user_input.delete(0, tk.END)
        chat_box.insert(tk.END, "AI: Thinking...\n")
        chat_box.config(state="disabled")
        chat_box.yview(tk.END)

        def get_ai_response():
            # Use shared Gemini helper
            reply = ask_gemini(query)

            chat_box.config(state="normal")
            # Replace the last "AI: Thinking..." with the real reply
            content = chat_box.get("1.0", tk.END)
            marker = "AI: Thinking...\n"
            if marker in content:
                content = content.replace(marker, f"AI: {reply}\n\n", 1)
                chat_box.delete("1.0", tk.END)
                chat_box.insert(tk.END, content)
            else:
                chat_box.insert(tk.END, f"AI: {reply}\n\n")
            chat_box.config(state="disabled")
            chat_box.yview(tk.END)

        threading.Thread(target=get_ai_response, daemon=True).start()

    send_btn = tk.Button(
        entry_frame,
        text="Send",
        command=send_message,
        bg="#00FFC6",
        fg="#0F111A",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        width=10
    )
    send_btn.pack(side="left", pady=5, padx=(0, 5))

    # NEW: Fullscreen button using open_ai_fullscreen
    fs_btn = tk.Button(
        entry_frame,
        text="Fullscreen",
        command=lambda: open_ai_fullscreen(chat_window),
        bg="#1A1C25",
        fg="#00FFC6",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        width=10
    )
    fs_btn.pack(side="left", pady=5)

    chat_window.transient(parent)
    chat_window.grab_set()


# === SPLASH SCREEN ===
def show_splash():
    splash = tk.Tk()
    splash.title("Cyber Forensic Suite - Initializing")
    splash.geometry("600x350")
    splash.config(bg="#0a0f1f")

    tk.Label(
        splash,
        text="🔒 CYBER FORENSIC SUITE",
        font=("Segoe UI", 20, "bold"),
        fg="#00ffff",
        bg="#0a0f1f"
    ).pack(pady=80)

    progress = ttk.Progressbar(splash, mode="indeterminate", length=350)
    progress.pack(pady=25)
    progress.start(15)

    def start_dashboard():
        progress.stop()
        splash.destroy()
        open_dashboard()

    splash.after(3000, start_dashboard)
    splash.mainloop()


# === MAIN DASHBOARD ===
def open_dashboard():
    root = tk.Tk()
    root.title("Cyber Forensic Suite - Dashboard")
    root.geometry("950x650")
    root.configure(bg="#0a0f1f")

    # === Header ===
    header_frame = tk.Frame(root, bg="#0a0f1f")
    header_frame.pack(fill="x", pady=20, padx=20)

    tk.Label(
        header_frame,
        text="🧠 CYBER FORENSIC SUITE",
        font=("Segoe UI", 22, "bold"),
        fg="#00ffff",
        bg="#0a0f1f"
    ).pack(side="left", padx=10)

    # AI Chat button (small window, with internal fullscreen option)
    tk.Button(
        header_frame,
        text="🤖 AI Chat",
        command=lambda: open_ai_chat(root),
        bg="#00ffff",
        fg="#0a0f1f",
        activebackground="#1a1f2b",
        activeforeground="#00ffff",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        width=10
    ).pack(side="right", padx=10)

    tk.Label(
        root,
        text="Select a forensic tool to begin your investigation",
        font=("Segoe UI", 12),
        fg="white",
        bg="#0a0f1f"
    ).pack(pady=5)

    # === 2x2 Tool Grid ===
    frame = tk.Frame(root, bg="#0a0f1f")
    frame.pack(pady=40)

    tools = [
        ("🧩 Image Steganography Tool", lambda: open_tool("steg_main.py")),
        ("💬 Chat Forensic Tool", lambda: open_tool("chat_forensic_tool.py")),
        ("🔌 USB Analysis Tool", lambda: open_tool("usb_tool.py")),
        ("🧾 File Integrity Tool", lambda: open_tool("file_integrity_tool.py")),
    ]

    def create_tool_button(parent, text, command, row, col):
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 12, "bold"),
            bg="#1e2a3a",
            fg="#00ffff",
            activebackground="#00ffff",
            activeforeground="#0a0f1f",
            relief="flat",
            width=25,
            height=4,
            command=command
        )
        btn.grid(row=row, column=col, padx=30, pady=30, sticky="nsew")

    for i, (name, cmd) in enumerate(tools):
        create_tool_button(frame, name, cmd, i // 2, i % 2)

    footer = tk.Label(
        root,
        text="Developed by Abijith C S | AI-Powered Cyber Forensic Suite",
        font=("Segoe UI", 9),
        fg="#00ffff",
        bg="#0a0f1f"
    )
    footer.pack(side="bottom", pady=15)

    root.mainloop()


# === Run splash first ===
if __name__ == "__main__":
    show_splash()
