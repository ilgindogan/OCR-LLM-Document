from transformers import AutoProcessor, AutoModelForVision2Seq
from PIL import Image

model_id = "Qwen/Qwen2.5-VL-3B-Instruct"
processor = AutoProcessor.from_pretrained(model_id)
model = AutoModelForVision2Seq.from_pretrained(model_id)

image = Image.open("ciktilar/image_6_3.jpg")

messages = [
    {"role": "user", "content": [
        {"type": "image", "image": image},
        {"type": "text", "text": "Extract the text from this image."}
    ]}
]
text = processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = processor(text=[text], images=[image], return_tensors="pt")

# prompt = "Extraxt the text from this image."
# inputs = processor(text=[prompt], images=[image], return_tensors="pt")

outputs = model.generate(**inputs, max_new_tokens=256)
result = processor.decode(outputs[0], skip_special_tokens=True)
print(result)

