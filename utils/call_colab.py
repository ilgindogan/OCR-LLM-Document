import requests

API_URL = "https://b1ed9d872d06.ngrok-free.app"  # Colab çıktısındaki URL
API_KEY = "supersecret"  # Colab'da belirlediğiniz anahtar

# 4.a) Dosya upload ile
with open("pdf_diff_outputs/edit_images/image_6_3.jpg", "rb") as f:
    files = {"file": ("image_6_3.jpg", f, "image/jpeg")}
    data = {"prompt": "Sadece görüntüdeki metni aynen çıkar. Ek açıklama yazma.", "max_new_tokens": "512"}
    r = requests.post(f"{API_URL}/ocr", files=files, data=data, headers={"X-API-Key": API_KEY}, timeout=120)

result = r.json()
print(r.status_code, result)

# Sonucu txt dosyasına kaydet
with open("ocr_result.txt", "w", encoding="utf-8") as out:
    out.write(result.get("text", str(result)))
