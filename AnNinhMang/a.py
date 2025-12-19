import time
import mss
import requests
import base64
from PIL import Image
import keyboard  # Thư viện mới cần cài đặt
import threading

TELEGRAM_TOKEN = "8071854245:AAFslBeaSkIF7IWPNnADomAg7sSZg3WlKfM"
TELEGRAM_CHAT_ID = "1904448621"

MODEL_ID = "gemini-2.5-flash"
IMAGE_NAME = "screen.png"
# ============================================


# ================= KEY ROTATION =================
KEY_FILE = "khoa.txt"
api_keys = []
current_key_index = 0
key_lock = threading.Lock()

def load_api_keys():
    global api_keys
    try:
        with open(KEY_FILE, "r", encoding="utf-8") as f:
            api_keys = [line.strip() for line in f if line.strip()]
        if not api_keys:
            raise Exception("File khoa.txt rỗng")
    except Exception as e:
        print("❌ Không thể đọc file khoa.txt:", e)
        exit(1)

def get_current_key():
    with key_lock:
        return api_keys[current_key_index]

def switch_to_next_key():
    global current_key_index
    with key_lock:
        current_key_index += 1
        if current_key_index >= len(api_keys):
            current_key_index = 0
        print(f"🔁 Đổi sang API key #{current_key_index + 1}")

# Biến cờ để kiểm soát trạng thái
is_processing = False

def send_telegram_message(text):
    """Gửi tin nhắn qua Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text
    }
    try:
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code != 200:
            print(f"❌ Lỗi Telegram: {response.text}")
    except Exception as e:
        print("❌ Lỗi Telegram:", e)
def solve_with_gemini():
    global is_processing
    is_processing = True

    try:
        print("📸 Đang chụp màn hình...")

        with mss.mss() as sct:
            monitor = sct.monitors[1]
            shot = sct.grab(monitor)
            img = Image.frombytes("RGB", shot.size, shot.rgb)
            img.save(IMAGE_NAME)

        with open(IMAGE_NAME, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode("utf-8")

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": (
                                "Đọc câu hỏi trắc nghiệm trong ảnh. "
                                "Mỗi câu chỉ trả lời đáp án đúng (A, B, C hoặc D). "
                                "Không cần giải thích."
                            )
                        },
                        {
                            "inlineData": {
                                "mimeType": "image/png",
                                "data": img_base64
                            }
                        }
                    ]
                }
            ]
        }

        # 🔁 Thử lần lượt từng key
        for _ in range(len(api_keys)):
            api_key = get_current_key()

            url = (
                "https://generativelanguage.googleapis.com/v1/"
                f"models/{MODEL_ID}:generateContent"
                f"?key={api_key}"
            )

            try:
                res = requests.post(url, json=payload, timeout=20)

                # ✅ Thành công
                if res.status_code == 200:
                    answer = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                    return answer

                # ❌ Lỗi key / quota → đổi key
                if res.status_code in (401, 403, 429):
                    print(f"⚠️ Key lỗi / hết quota ({res.status_code})")
                    switch_to_next_key()
                    continue

                return f"Lỗi AI ({res.status_code}): {res.text}"

            except requests.exceptions.RequestException:
                print("⚠️ Lỗi kết nối, đổi key...")
                switch_to_next_key()

        return "❌ Tất cả API key đều lỗi hoặc hết quota"

    except Exception as e:
        return f"Lỗi AI: {e}"

    finally:
        is_processing = False

def process_screenshot():
    """Xử lý chụp màn hình và gửi kết quả"""
    if is_processing:
        print("⚠️ Đang xử lý ảnh trước đó, vui lòng chờ...")
        return
    
    # Chạy trong thread riêng để không block phím tắt
    thread = threading.Thread(target=process_in_thread)
    thread.daemon = True
    thread.start()

def process_in_thread():
    """Xử lý trong thread riêng"""
    answer = solve_with_gemini()
    print(f"🧠 Đáp án: {answer}")
    
    # Gửi qua Telegram
    if TELEGRAM_TOKEN and TELEGRAM_CHAT_ID:
        send_telegram_message(f"Đáp án: {answer}")

def setup_hotkey():
    """Thiết lập phím tắt Alt+Z"""
    print("🎮 Đang thiết lập phím tắt Alt+Z...")
    print("✅ Nhấn Alt+Z để chụp màn hình và phân tích")
    print("📋 Nhấn Ctrl+C để thoát chương trình")
    print("-" * 50)
    
    # Thiết lập hotkey Alt+Z
    keyboard.add_hotkey('alt+z', process_screenshot)
    
    # Giữ chương trình chạy
    keyboard.wait('ctrl+c')  # Thoát khi nhấn Ctrl+C
def main():
    print(f"🚀 Gemini Auto Solver (Model: {MODEL_ID})")
    print("🔔 Đáp án sẽ được gửi qua Telegram.")
    print("-" * 50)

    load_api_keys()   # ✅ Load toàn bộ key từ khoa.txt

    setup_hotkey()    # ✅ Bắt phím Alt+Z


if __name__ == "__main__":
    main()