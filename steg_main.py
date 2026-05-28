import tkinter as tk
from tkinter import messagebox
import subprocess

def open_tool(script):
    """Launches a steganography tool."""
    try:
        subprocess.Popen(["python", script])
    except Exception as e:
        messagebox.showerror("Error", f"Failed to open {script}\n\n{e}")

def stegano_main():
    root = tk.Tk()
    root.title("Image Steganography Tools")
    root.geometry("700x450")
    root.config(bg="#0F111A")

    tk.Label(
        root,
        text="🧩 IMAGE STEGANOGRAPHY SUITE",
        font=("Segoe UI", 18, "bold"),
        fg="#00FFC6",
        bg="#0F111A"
    ).pack(pady=20)

    frame = tk.Frame(root, bg="#0F111A")
    frame.pack(pady=30)

    tools = [
        ("🔒 Hide Message", lambda: open_tool("steg_hide_tool.py")),
        ("🔍 Reveal Hidden Message", lambda: open_tool("steg_reveal_tool.py")),
        ("🧾 View Image Metadata", lambda: open_tool("metadata_tool.py")),
    ]

    for i, (text, cmd) in enumerate(tools):
        tk.Button(
            frame,
            text=text,
            command=cmd,
            bg="#1A1C25",
            fg="#00FFC6",
            activebackground="#00FFC6",
            activeforeground="#0F111A",
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            width=25,
            height=3
        ).grid(row=i, column=0, pady=12)

    tk.Button(
        root,
        text="⬅ Back to Dashboard",
        command=root.destroy,
        bg="#FF3B3B",
        fg="white",
        font=("Segoe UI", 11, "bold"),
        relief="flat",
        width=18
    ).pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    stegano_main()
