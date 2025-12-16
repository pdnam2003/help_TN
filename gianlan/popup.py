import tkinter as tk

def show_popup(text, duration=7000):
    root = tk.Tk()

    # Không viền – không taskbar
    root.overrideredirect(True)

    # Luôn nổi
    root.attributes("-topmost", True)

    # Độ mờ
    root.attributes("-alpha", 0.85)

    # Kích thước popup
    width = 420
    height = 240

    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()

    x = screen_w - width - 20
    y = screen_h - height - 60

    root.geometry(f"{width}x{height}+{x}+{y}")

    # Không focus, không nhận input
    root.focus_force()
    root.grab_release()

    frame = tk.Frame(root, bg="#1e1e1e")
    frame.pack(expand=True, fill="both")

    text_box = tk.Label(
        frame,
        text=text,
        bg="#1e1e1e",
        fg="#eaeaea",
        font=("Segoe UI", 10),
        justify="left",
        anchor="nw",
        wraplength=390
    )
    text_box.pack(expand=True, fill="both", padx=12, pady=12)

    # Tự đóng sau duration ms (7s)
    root.after(duration, root.destroy)

    root.mainloop()
