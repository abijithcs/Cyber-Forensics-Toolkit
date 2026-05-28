import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image


def decode_image(image_path):
    image = Image.open(image_path)
    width, height = image.size
    bits = []
    message = ""

    for row in range(height):
        for col in range(width):
            pixel = image.getpixel((col, row))
            bits.append(pixel[0] & 1)

    # Convert bits to characters
    for b in range(0, len(bits), 8):
        byte = bits[b:b + 8]
        char = chr(int("".join(map(str, byte)), 2))
        message += char
        if message.endswith("#####"):
            return message[:-5]  # remove delimiter

    return "No hidden message found."


def browse_image():
    filename = filedialog.askopenfilename(
        title="Select Encoded Image",
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )
    entry_image.delete(0, tk.END)
    entry_image.insert(0, filename)


def reveal_message():
    image_path = entry_image.get()
    if not image_path:
        messagebox.showwarning("Warning", "Please select an image.")
        return

    try:
        message = decode_image(image_path)
        text_output.delete("1.0", tk.END)
        text_output.insert(tk.END, message)
        messagebox.showinfo("Success", "Message revealed successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to reveal message: {e}")


# === UI ===
root = tk.Tk()
root.title("🔍 Reveal Hidden Message")
root.geometry("600x450")
root.configure(bg="#0a0f1f")

tk.Label(root, text="Reveal Hidden Message from Image", font=("Segoe UI", 16, "bold"), fg="#00ffff", bg="#0a0f1f").pack(pady=10)

frame = tk.Frame(root, bg="#0a0f1f")
frame.pack(pady=10)

tk.Label(frame, text="Select Encoded Image:", bg="#0a0f1f", fg="white").grid(row=0, column=0, sticky="e", padx=5, pady=5)
entry_image = tk.Entry(frame, width=45)
entry_image.grid(row=0, column=1, padx=5)
tk.Button(frame, text="Browse", command=browse_image, bg="#1e2a3a", fg="#00ffff").grid(row=0, column=2, padx=5)

tk.Label(frame, text="Revealed Message:", bg="#0a0f1f", fg="white").grid(row=1, column=0, sticky="ne", padx=5, pady=10)
text_output = tk.Text(frame, width=45, height=10)
text_output.grid(row=1, column=1, columnspan=2, padx=5, pady=10)

tk.Button(root, text="Reveal Message", command=reveal_message, font=("Segoe UI", 12, "bold"),
          bg="#00ffff", fg="#0a0f1f", width=20).pack(pady=20)

root.mainloop()
