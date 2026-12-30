import os
import json
import requests
from pathlib import Path

# Set your API key in your environment, or replace os.environ.get(...) with your key string
api_key = os.environ.get("OPENAI_API_KEY", "")
url = "https://api.openai.com/v1/chat/completions"

# Active OpenAI models include gpt-6.2-sol (general), gpt-6-luna (fast/low-cost), or gpt-6.3-astra (complex reasoning)
model = "gpt-6.1-terra"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
}

messages = []
interaction_number = 1

def send_message(user_text):
    global interaction_number

    # 1. Append the user turn
    messages.append({
        "role": "user",
        "content": user_text
    })

    payload = {
        "model": model,
        "reasoning_effort": "none",
        "messages": messages,
        "temperature": 0
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    response_data = response.json()

    assistant_message = response_data["choices"][0]["message"]
    messages.append({
        "role": assistant_message["role"],
        "content": assistant_message["content"]
    })


    interaction_number += 1

    return response_data

def read_prompts():
    global messages
    global interaction_number
    current_folder = Path(".")

    for file_path in current_folder.glob("prompt_openai_*.json"):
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
