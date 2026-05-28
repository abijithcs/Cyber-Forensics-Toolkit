import os
import psutil
import shutil
import subprocess
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from ai_helper import open_ai_fullscreen


# ------------------------
#  Low-level helper functions
# ------------------------

def find_usb_drives():
    """Return a list of removable drive letters, e.g., ['E:\\', 'F:\\']"""
    usb_drives = []
    for part in psutil.disk_partitions(all=False):
        if 'removable' in part.opts.lower():
            usb_drives.append(part.device)
    return usb_drives


def run_command(cmd):
    """Run a system command and return stdout as text."""
    try:
        out = subprocess.check_output(
            cmd,
            stderr=subprocess.STDOUT,
            text=True,
            shell=True
        )
        return out
    except Exception as e:
        print(f"[DEBUG] Command failed: {cmd} -> {e}")
        return ""


def check_encryption_status(drive: str) -> str:
    """
    Uses 'manage-bde -status' to check if a drive is protected by BitLocker.
    Only works on Windows with BitLocker.
    """
    drive_letter = drive.rstrip("\\")
    cmd = f"manage-bde -status {drive_letter}"
    output = run_command(cmd)

    if not output:
        return "Unknown (manage-bde not available or insufficient permission)."

    # Very simple parsing
    if "BitLocker Drive Encryption" in output:
        if "Percentage Encrypted: 100%" in output:
            return "Encrypted (BitLocker – 100%)"
        if "Protection Status: Protection On" in output:
            return "Encrypted (BitLocker – protection on)"
        if "Percentage Encrypted" in output:
            return "Partially encrypted (BitLocker)"
        return "BitLocker detected but status unclear."
    else:
        return "No BitLocker encryption detected."


def analyse_usage(drive: str):
    """
    Walks through USB file system and calculates:
    - total files
    - total folders
    - total size (MB)
    - oldest & newest modified times
    """
    total_files = 0
    total_dirs = 0
    total_size = 0
    oldest_time = None
    newest_time = None

    for root, dirs, files in os.walk(drive):
        total_dirs += len(dirs)
        for f in files:
            path = os.path.join(root, f)
            try:
                stat = os.stat(path)
            except (PermissionError, FileNotFoundError):
                continue

            total_files += 1
            total_size += stat.st_size
            mtime = stat.st_mtime

            if oldest_time is None or mtime < oldest_time:
                oldest_time = mtime
            if newest_time is None or mtime > newest_time:
                newest_time = mtime

    def fmt_time(t):
        if t is None:
            return "N/A"
        return datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M:%S")

    return {
        "total_files": total_files,
        "total_dirs": total_dirs,
        "total_size_mb": f"{total_size / (1024 * 1024):.2f} MB",
        "oldest_mtime": fmt_time(oldest_time),
        "newest_mtime": fmt_time(newest_time),
    }


def find_recycle_bin(drive: str):
    """Return $RECYCLE.BIN path if exists on drive."""
    path = os.path.join(drive, "$RECYCLE.BIN")
    return path if os.path.isdir(path) else None


def list_deleted_files(drive: str):
    """List file paths found inside $RECYCLE.BIN on the drive."""
    recycle_bin = find_recycle_bin(drive)
    deleted_files = []
    if not recycle_bin:
        return deleted_files

    for root, dirs, files in os.walk(recycle_bin):
        for f in files:
            deleted_files.append(os.path.join(root, f))
    return deleted_files


def restore_deleted_files(drive: str, output_folder: str) -> int:
    """Copy deleted items from $RECYCLE.BIN to output_folder."""
    deleted_files = list_deleted_files(drive)
    if not deleted_files:
        return 0

    os.makedirs(output_folder, exist_ok=True)
    count = 0
    for src in deleted_files:
        try:
            name = os.path.basename(src)
            dst = os.path.join(output_folder, name)
            shutil.copy2(src, dst)
            count += 1
        except Exception as e:
            print(f"[DEBUG] Failed to restore {src}: {e}")
            continue
    return count


# ------------------------
#  Tkinter GUI
# ------------------------

class USBForensicApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🔌 USB Forensic Analysis Tool")
        self.geometry("750x550")
        self.configure(bg="#0a0f1f")

        self.selected_drive = tk.StringVar()

        self._build_ui()
        self._load_drives()

    def _build_ui(self):
        header = tk.Label(
            self,
            text="🔌 USB FORENSIC ANALYSIS TOOL",
            font=("Segoe UI", 16, "bold"),
            fg="#00ffff",
            bg="#0a0f1f"
        )
        header.pack(pady=10)

        # Drive selection frame
        top_frame = tk.Frame(self, bg="#0a0f1f")
        top_frame.pack(pady=5, padx=10, fill="x")

        tk.Label(
            top_frame,
            text="Select USB Drive:",
            font=("Segoe UI", 11),
            fg="white",
            bg="#0a0f1f"
        ).pack(side="left", padx=(0, 10))

        self.drive_combo = ttk.Combobox(
            top_frame,
            textvariable=self.selected_drive,
            width=15,
            state="readonly"
        )
        self.drive_combo.pack(side="left")

        refresh_btn = tk.Button(
            top_frame,
            text="Refresh",
            command=self._load_drives,
            bg="#1e2a3a",
            fg="#00ffff",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            width=10
        )
        refresh_btn.pack(side="left", padx=10)

        scan_btn = tk.Button(
            top_frame,
            text="Scan USB",
            command=self.scan_usb,
            bg="#00ffff",
            fg="#0a0f1f",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            width=12
        )
        scan_btn.pack(side="left", padx=10)

        # Output area
        self.output_box = scrolledtext.ScrolledText(
            self,
            wrap=tk.WORD,
            width=80,
            height=20,
            font=("Consolas", 10),
            bg="#1a1f2b",
            fg="white",
            insertbackground="#00ffff"
        )
        self.output_box.pack(padx=10, pady=15, fill="both", expand=True)

        # Restore deleted files button
        self.restore_btn = tk.Button(
            self,
            text="Restore Deleted Files from $RECYCLE.BIN",
            command=self.restore_deleted,
            bg="#ffcc00",
            fg="#0a0f1f",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            state="disabled"
        )
        self.restore_btn.pack(pady=(0, 10))

    def _load_drives(self):
        drives = find_usb_drives()
        self.drive_combo["values"] = drives
        if drives:
            self.drive_combo.current(0)
        else:
            self.drive_combo.set("")
        self._log("Detected USB drives: " + (", ".join(drives) if drives else "None"))

    def _log(self, text):
        self.output_box.config(state="normal")
        self.output_box.insert(tk.END, text + "\n")
        self.output_box.config(state="disabled")
        self.output_box.see(tk.END)

    def scan_usb(self):
        drive = self.selected_drive.get()
        if not drive:
            messagebox.showwarning("No Drive", "Please select a USB drive first.")
            return

        self.output_box.config(state="normal")
        self.output_box.delete("1.0", tk.END)
        self.output_box.config(state="disabled")

        self._log(f"=== USB Forensic Report for {drive} ===")
        self._log("-" * 60)

        # Encryption
        self._log("[*] Checking encryption status...")
        enc_status = check_encryption_status(drive)
        self._log(f"Encryption status: {enc_status}\n")

        # Usage
        self._log("[*] Analysing file system usage...")
        usage = analyse_usage(drive)
        self._log("File system usage:")
        self._log(f"  Total files   : {usage['total_files']}")
        self._log(f"  Total folders : {usage['total_dirs']}")
        self._log(f"  Total size    : {usage['total_size_mb']}")
        self._log(f"  Oldest file   : {usage['oldest_mtime']}")
        self._log(f"  Newest file   : {usage['newest_mtime']}\n")

        # Deleted items
        self._log("[*] Scanning $RECYCLE.BIN for deleted items...")
        deleted = list_deleted_files(drive)
        if deleted:
            self._log(f"Deleted items found in $RECYCLE.BIN: {len(deleted)}")
            self.restore_btn.config(state="normal")
        else:
            self._log("No deleted items found in $RECYCLE.BIN or folder missing.")
            self.restore_btn.config(state="disabled")

        self._log("\nAnalysis complete. Use results for lawful forensic purposes only.")

    def restore_deleted(self):
        drive = self.selected_drive.get()
        if not drive:
            messagebox.showwarning("No Drive", "Please select a USB drive first.")
            return

        folder = filedialog.askdirectory(
            title="Select folder to restore deleted files into"
        )
        if not folder:
            return

        self._log(f"\n[*] Restoring deleted files to: {folder}")
        count = restore_deleted_files(drive, folder)
        self._log(f"Restored {count} files.")
        messagebox.showinfo("Restore Complete", f"Restored {count} files to:\n{folder}")


def main():
    app = USBForensicApp()
    app.mainloop()


if __name__ == "__main__":
    main()
