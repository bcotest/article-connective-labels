import os
import json
import requests
from pathlib import Path


api_key = os.environ.get("GEMINI_API_KEY", "")
model = "gemini-4-hydrogen"
url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

headers = {
    "Content-Type": "application/json",
    "x-goog-api-key": api_key
}

messages = []
interaction_number = 1

def send_message(user_text):
    global interaction_number
    global messages

    messages.append({
        "role": "user",
        "parts": [{"text": user_text}]
    })

    payload = {
            "contents": messages,
        "generationConfig": {
            "temperature": 0
        }
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    response_data = response.json()

    assistant_content = response_data["candidates"][0]["content"]
    messages.append(assistant_content)



    interaction_number += 1

    return response_data

def read_prompts():
    global messages
    global interaction_number
    current_folder = Path(".")

    for file_path in current_folder.glob("prompt_gemini_*.json"):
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





