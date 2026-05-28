import tkinter as tk
from tkinter import filedialog, messagebox
import exifread

def show_metadata():
    file_path = filedialog.askopenfilename(title="Select Image", filetypes=[("Image Files", "*.jpg *.jpeg *.png")])
    if not file_path:
        return

    try:
        with open(file_path, 'rb') as f:
            tags = exifread.process_file(f)
        text_box.delete("1.0", tk.END)
        if tags:
            for tag, value in tags.items():
                text_box.insert(tk.END, f"{tag}: {value}\n")
        else:
            text_box.insert(tk.END, "[No metadata found in this image.]")
    except Exception as e:
        messagebox.showerror("Error", f"❌ Failed to extract metadata:\n{e}")

# --- GUI ---
root = tk.Tk()
root.title("Cyber Forensic Suite — Metadata Viewer")
root.geometry("600x450")
root.config(bg="#0F111A")

header = tk.Label(root, text="🧾 IMAGE METADATA ANALYSIS", font=("Segoe UI Semibold", 16), bg="#1A1C25", fg="#00FFC6", pady=10)
header.pack(fill="x")

select_btn = tk.Button(root, text="📂 Select Image", command=show_metadata, bg="#00FFC6", fg="#0F111A", font=("Segoe UI", 12, "bold"), width=18)
select_btn.pack(pady=15)

text_box = tk.Text(root, height=15, width=70, font=("Consolas", 10), bg="#1A1C25", fg="#EAEAEA", insertbackground="#00FFC6", relief="flat", padx=10, pady=10)
text_box.pack(pady=10)

exit_btn = tk.Button(root, text="❌ Exit", command=root.destroy, bg="#FF3B3B", fg="white", font=("Segoe UI", 12, "bold"), width=10)
exit_btn.pack(pady=10)

footer = tk.Label(root, text="CYBER FORENSIC SUITE | Developed by Abijith C S", font=("Consolas", 9), fg="#666", bg="#0F111A")
footer.pack(side="bottom", pady=10)

root.mainloop()
