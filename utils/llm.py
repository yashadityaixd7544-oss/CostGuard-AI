import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"  # Change to any model you have pulled, e.g. "mistral", "qwen2.5", "llama3.3"

def ask_llm(system_prompt: str, user_prompt: str, retries: int = 5) -> str:
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt}
        ],
        "stream": False,
        "options": {
            "temperature": 0.3
        }
    }

    for attempt in range(retries):
        try:
            response = requests.post(OLLAMA_URL, json=payload, timeout=120)
            response.raise_for_status()
            return response.json()["message"]["content"]
        except requests.exceptions.ConnectionError:
            raise Exception(
                "Cannot connect to Ollama. Make sure it's running: `ollama serve`"
            )
        except Exception as e:
            if attempt < retries - 1:
                continue
            raise Exception(f"Ollama request failed after {retries} attempts: {e}")

    raise Exception("Retries exhausted.")