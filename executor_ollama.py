import requests
import io
import json
from pathlib import Path

url = 'http://127.0.0.1:11434/api/chat'

model = "llama3.2"


messages = []
interaction_number = 1

def send_message(user_text):
    global interaction_number
    messages.append({"role": "user", "content": user_text})

    payload = {
        "model": model,
        "messages": messages,
        "options": {"temperature": 0},
        "stream": False
    }
    response = requests.post(url, json=payload)
    response.raise_for_status()

    response_data = response.json()
    messages.append(response_data["message"])

    interaction_number += 1
    return response_data

def read_prompts():
    global messages
    global interaction_number
    current_folder = Path(".")

    for file_path in current_folder.glob("prompt_ollama_*.json"):
        print(f"Reading: {file_path.name}")
        file_answer_name = file_path.name.replace(".json", "")
        file_data = []

        # Open and parse the JSON content
        with file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        messages = []
        interaction_number = 1

        for prompt in data["prompts"]:
            current_turn = interaction_number
            response_data = send_message(prompt)

            file_data_prompt = {
                "interaction_number": current_turn,
                "prompt": prompt,
                "answer": response_data
            }
            file_data.append(file_data_prompt)

        with open(f"answers_{file_answer_name}.json", "w", encoding="utf-8") as file:
            json.dump(file_data, file, indent=2)        


read_prompts()

