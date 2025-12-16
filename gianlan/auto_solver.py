import time
import base64
import mss
from PIL import Image
import tkinter as tk
from openai import OpenAI

# ================== CONFIG ==================
API_KEY = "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"
MODEL = "gpt-4.1-mini"

POPUP_DURATION = 5000  
INTERVAL = 2           
IMAGE_NAME = "screen.png"
# ============================================

client = OpenAI(api_key=API_KEY)


# ====== POPUP PASSIVE ======
def show_popup(text, duration):
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    root.attributes("-alpha", 0.88)

    width = 520
    height = 180

    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    x = sw - width - 20
    y = sh - height - 60

    root.geometry(f"{width}x{height}+{x}+{y}")

    frame = tk.Frame(root, bg="#1e1e1e")
    frame.pack(expand=True, fill="both")

    label = tk.Label(
        frame,
        text=text,
        fg="#ffffff",
        bg="#1e1e1e",
        font=("Segoe UI", 11, "bold"),
        wraplength=480,
        justify="left",
        anchor="nw"
    )
    label.pack(expand=True, fill="both", padx=14, pady=14)

    root.after(duration, root.destroy)
    root.mainloop()


# ====== SCREENSHOT ======
def take_screenshot():
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        shot = sct.grab(monitor)
        img = Image.frombytes("RGB", shot.size, shot.rgb)
        img.save(IMAGE_NAME)


# ====== SEND TO AI ======
def solve_with_ai():
    with open(IMAGE_NAME, "rb") as f:
        image_base64 = base64.b64encode(f.read()).decode()

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "Đọc đề bài trong ảnh và CHỈ TRẢ VỀ ĐÁP ÁN CUỐI CÙNG. "
                            "Không giải thích, không mô tả, không markdown."
                        )
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_base64}"
                        }
                    }
                ]
            }
        ],
        max_tokens=200
    )

    return response.choices[0].message.content.strip()


# ====== MAIN LOOP ======
print("🚀 Auto Solver đang chạy... (Ctrl+C để dừng)\n")

while True:
    print("📸 Chụp màn hình...")
    take_screenshot()

    print("📤 Gửi AI...")
    try:
        answer = solve_with_ai()
    except Exception as e:
        answer = f"Lỗi AI: {e}"

    print("🧠 Đáp án:", answer)

    show_popup(answer, POPUP_DURATION)

    print(f"⏳ Chờ {INTERVAL}s cho vòng tiếp theo...\n")
    time.sleep(INTERVAL)
