import requests

url = "http://localhost:11434/api/generate"

prompt = "Responde en JSON: {'mensaje': 'hola'}"

response = requests.post(url, json={
    "model": "qwen2.5:3b",
    "prompt": prompt,
    "stream": False
})

print(response.json()["response"])