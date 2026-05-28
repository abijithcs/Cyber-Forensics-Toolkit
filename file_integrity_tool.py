import hashlib
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from datetime import datetime

LOG_FILE = "file_integrity_log.txt"


def calculate_hash(file_path):
    """Generate SHA256 hash for a file."""
    sha256 = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            for block in iter(lambda: f.read(4096), b""):
                sha256.update(block)
        return sha256.hexdigest()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read file: {e}")
        return None


class FileIntegrityTool:
    def __init__(self, root):
        self.root = root
        self.root.title("🧩 File Integrity Checker - AI_CyberSuite")
        self.root.geometry("650x420")
        self.root.config(bg="#0f172a")

        title = tk.Label(root, text="File Integrity Verification Tool",
                         font=("Segoe UI", 15, "bold"), fg="white", bg="#0f172a")
        title.pack(pady=10)

        self.text_area = scrolledtext.ScrolledText(root, width=75, height=18,
                                                   bg="#1e293b", fg="white", wrap=tk.WORD)
        self.text_area.pack(padx=10, pady=5)
        self.text_area.insert(tk.END, "Ready to verify file integrity...\n")
        self.text_area.config(state="disabled")

        # Buttons
        button_frame = tk.Frame(root, bg="#0f172a")
        button_frame.pack(pady=10)

        tk.Button(button_frame, text="🧮 Calculate File Hash",
                  command=self.calculate_file_hash, width=22, bg="#334155", fg="white").grid(row=0, column=0, padx=5)

        tk.Button(button_frame, text="📁 Compare Two Files",
                  command=self.compare_files, width=22, bg="#334155", fg="white").grid(row=0, column=1, padx=5)

        tk.Button(button_frame, text="📜 View Log",
                  command=self.show_log, width=22, bg="#334155", fg="white").grid(row=0, column=2, padx=5)

    def log(self, text):
        """Log events to both GUI and file."""
        self.text_area.config(state="normal")
        self.text_area.insert(tk.END, text + "\n")
        self.text_area.config(state="disabled")
        self.text_area.see(tk.END)
        with open(LOG_FILE, "a") as f:
            f.write(f"[{datetime.now()}] {text}\n")

    def calculate_file_hash(self):
        """Let user select a file and compute hash."""
        file_path = filedialog.askopenfilename(title="Select File to Hash")
        if file_path:
            file_hash = calculate_hash(file_path)
            if file_hash:
                self.log(f"File: {os.path.basename(file_path)}\nSHA256: {file_hash}")
                messagebox.showinfo("Hash Calculated", f"SHA256 Hash:\n{file_hash}")

    def compare_files(self):
        """Compare hash values of two selected files."""
        file1 = filedialog.askopenfilename(title="Select First File")
        if not file1:
            return
        file2 = filedialog.askopenfilename(title="Select Second File")
        if not file2:
            return

        hash1 = calculate_hash(file1)
        hash2 = calculate_hash(file2)

        if hash1 and hash2:
            if hash1 == hash2:
                result = "✅ Files are identical (Hashes match)"
            else:
                result = "⚠️ Files differ (Hashes do not match)"
            self.log(f"Comparison Result:\n{os.path.basename(file1)} ↔ {os.path.basename(file2)}\n{result}")
            messagebox.showinfo("Comparison Result", result)

    def show_log(self):
        """Display log file content."""
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r") as f:
                logs = f.read()
            self.text_area.config(state="normal")
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, logs)
            self.text_area.config(state="disabled")
        else:
            messagebox.showwarning("No Log", "No log file found yet.")


if __name__ == "__main__":
    root = tk.Tk()
    app = FileIntegrityTool(root)
    root.mainloop()
