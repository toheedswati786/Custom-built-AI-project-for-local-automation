import requests
import json
from typing import List, Dict, Any, Optional

class OllamaClient:
    # Recommended models: 
    # - "llama3" (8GB+ RAM, High quality)
    # - "phi3" (4GB RAM, Fast & Lighter)
    # - "qwen2:0.5b" (2GB RAM, Extremely fast/Low quality)
    
    def __init__(self, model: str = "tinyllama", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = f"{base_url}/api/generate"

    def generate(self, prompt: str, system: Optional[str] = None) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": "json"
        }
        if system:
            payload["system"] = system

        try:
            response = requests.post(self.base_url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("response", "")
        except requests.exceptions.RequestException as e:
            return json.dumps({"error": f"Ollama connection error: {str(e)}"})

if __name__ == "__main__":
    # Quick test
    client = OllamaClient()
    print("Testing Ollama connection...")
    res = client.generate("Hello, are you ready?")
    print(res)
