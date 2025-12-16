import mss
from PIL import Image
import time

# Đợi 2 giây để bạn chuẩn bị mở bài cần chụp
print("Chuẩn bị chụp màn hình sau 2 giây...")
time.sleep(2)

with mss.mss() as sct:
    monitor = sct.monitors[1]  # màn hình chính
    screenshot = sct.grab(monitor)

    img = Image.frombytes(
        "RGB",
        screenshot.size,
        screenshot.rgb
    )

    img.save("screen.png")
    print("✅ Đã lưu ảnh screen.png")