import base64
from openai import OpenAI
from popup import show_popup

client = OpenAI(

    api_key = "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"
)

with open("screen.png", "rb") as f:
    image_bytes = f.read()

image_base64 = base64.b64encode(image_bytes).decode("utf-8")

print("📤 Đang gửi ảnh cho AI...")

response = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Hãy đọc đề bài trong ảnh và giải chi tiết từng bước."},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{image_base64}"
                    }
                }
            ]
        }
    ],
    max_tokens=1000
)

answer = response.choices[0].message.content

print("\n🧠 KẾT QUẢ AI:")
print(answer)

show_popup(answer)