import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import re

# === Simple AI Helper Simulation ===
def ai_helper_response(query):
    query = query.lower()
    if "whatsapp" in query:
        return "To analyze WhatsApp chats, import the exported .txt file and check for deleted or modified timestamps."
    elif "telegram" in query:
        return "Telegram chat data can be extracted from the 'export_results' folder or JSON logs."
    elif "decrypt" in query:
        return "If messages appear encrypted, look for Base64, Hex, or Caesar cipher patterns. I can assist in decoding those."
    elif "evidence" in query:
        return "Ensure chat exports are unaltered. Cross-verify timestamps, sender IDs, and metadata."
    else:
        return "Try asking about WhatsApp, Telegram, or chat decryption steps."

# === Chat Analyzer ===
def analyze_chat(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = f.read()

        messages = re.findall(r"\d{1,2}/\d{1,2}/\d{2,4},.*?: (.*)", data)
        suspicious = [m for m in messages if "delete" in m.lower() or "remove" in m.lower()]

        result = f"Total Messages Found: {len(messages)}\n"
        result += f"Suspicious Messages: {len(suspicious)}\n\n"

        if suspicious:
            result += "⚠️ Possible deleted/altered chats:\n" + "\n".join(suspicious[:10])
        else:
            result += "✅ No deleted or suspicious chat traces found."

        return result

    except Exception as e:
        return f"Error analyzing file: {e}"

# === UI ===
root = tk.Tk()
root.title("Chat Forensic Tool")
root.geometry("900x600")
root.configure(bg="#0a0f1f")

header = tk.Label(root, text="💬 Chat Forensic Tool", font=("Segoe UI", 18, "bold"), fg="#00ffff", bg="#0a0f1f")
header.pack(pady=20)

frame = tk.Frame(root, bg="#0a0f1f")
frame.pack(pady=10)

output_box = scrolledtext.ScrolledText(root, width=100, height=20, bg="#1e2a3a", fg="white", font=("Consolas", 10))
output_box.pack(pady=15)

def open_file():
    file_path = filedialog.askopenfilename(filetypes=[("Chat Files", "*.txt *.log *.json"), ("All Files", "*.*")])
    if file_path:
        result = analyze_chat(file_path)
        output_box.delete(1.0, tk.END)
        output_box.insert(tk.END, result)

def ai_respond():
    query = ai_entry.get()
    response = ai_helper_response(query)
    output_box.insert(tk.END, f"\n\n🤖 AI Assistant: {response}\n")
    ai_entry.delete(0, tk.END)

btn_frame = tk.Frame(root, bg="#0a0f1f")
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="📂 Import Chat File", font=("Segoe UI", 11, "bold"), bg="#00ffff", fg="#0a0f1f",
          relief="flat", command=open_file).grid(row=0, column=0, padx=10)

tk.Button(btn_frame, text="🧠 Run AI Assistant", font=("Segoe UI", 11, "bold"), bg="#00ffff", fg="#0a0f1f",
          relief="flat", command=ai_respond).grid(row=0, column=1, padx=10)

ai_entry = tk.Entry(root, width=70, font=("Segoe UI", 10))
ai_entry.pack(pady=5)
ai_entry.insert(0, "Ask AI anything about chat analysis, decryption or evidence...")

footer = tk.Label(root, text="AI Chat Forensic Tool | Developed by Abijith C S", font=("Segoe UI", 9), fg="#00ffff", bg="#0a0f1f")
footer.pack(side="bottom", pady=10)

root.mainloop()
