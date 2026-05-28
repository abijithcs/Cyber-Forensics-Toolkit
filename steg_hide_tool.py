import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import os


def encode_image(image_path, message, output_path):
    image = Image.open(image_path)
    encoded = image.copy()
    width, height = image.size
    index = 0

    # Add a delimiter to mark the end of message
    message += "#####"

    for row in range(height):
        for col in range(width):
            if index < len(message) * 8:
                pixel = list(image.getpixel((col, row)))
                ascii_val = ord(message[index // 8])
                bit = (ascii_val >> (7 - index % 8)) & 1
                pixel[0] = pixel[0] & ~1 | bit  # Modify only the red channel
                encoded.putpixel((col, row), tuple(pixel))
                index += 1
            else:
                break
        if index >= len(message) * 8:
            break

    encoded.save(output_path)
    return True


def browse_image():
    filename = filedialog.askopenfilename(
        title="Select Image",
        filetypes=[("Image Files", "*.png *.jpg *.jpeg")]
    )
    entry_image.delete(0, tk.END)
    entry_image.insert(0, filename)


def save_as():
    filename = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG Image", "*.png")],
        title="Save Encoded Image As"
    )
    entry_output.delete(0, tk.END)
    entry_output.insert(0, filename)


def hide_message():
    image_path = entry_image.get()
    message = text_message.get("1.0", tk.END).strip()
    output_path = entry_output.get()

    if not image_path or not message or not output_path:
        messagebox.showwarning("Warning", "Please select image, enter message, and choose output file.")
        return

    try:
        encode_image(image_path, message, output_path)
        messagebox.showinfo("Success", f"Message hidden successfully!\nSaved as: {output_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to hide message: {e}")


# === UI ===
root = tk.Tk()
root.title("🔒 Hide Message in Image")
root.geometry("600x450")
root.configure(bg="#0a0f1f")

tk.Label(root, text="Hide Secret Message in Image", font=("Segoe UI", 16, "bold"), fg="#00ffff", bg="#0a0f1f").pack(pady=10)

frame = tk.Frame(root, bg="#0a0f1f")
frame.pack(pady=10)

tk.Label(frame, text="Select Image:", bg="#0a0f1f", fg="white").grid(row=0, column=0, sticky="e", padx=5, pady=5)
entry_image = tk.Entry(frame, width=45)
entry_image.grid(row=0, column=1, padx=5)
tk.Button(frame, text="Browse", command=browse_image, bg="#1e2a3a", fg="#00ffff").grid(row=0, column=2, padx=5)

tk.Label(frame, text="Enter Secret Message:", bg="#0a0f1f", fg="white").grid(row=1, column=0, sticky="ne", padx=5, pady=5)
text_message = tk.Text(frame, width=45, height=5)
text_message.grid(row=1, column=1, padx=5, pady=5, columnspan=2)

tk.Label(frame, text="Save Output Image As:", bg="#0a0f1f", fg="white").grid(row=2, column=0, sticky="e", padx=5, pady=5)
entry_output = tk.Entry(frame, width=45)
entry_output.grid(row=2, column=1, padx=5)
tk.Button(frame, text="Save As", command=save_as, bg="#1e2a3a", fg="#00ffff").grid(row=2, column=2, padx=5)

tk.Button(root, text="Hide Message", command=hide_message, font=("Segoe UI", 12, "bold"),
          bg="#00ffff", fg="#0a0f1f", width=20).pack(pady=20)

root.mainloop()
