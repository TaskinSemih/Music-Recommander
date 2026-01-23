import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Using environment variable for security
API_KEY = os.environ.get("GROQ_API_KEY")

class GroqClient:
    def __init__(self):
        self.client = Groq(api_key=API_KEY)
        self.model = "llama-3.1-8b-instant" # Updated to Llama 3.1

    def generate(self, system_prompt, user_prompt, temperature=0.7):
        # Let exceptions bubble up to the UI
        print(f"DEBUG: Generating with model {self.model}...")
        print(f"DEBUG: User Prompt: {user_prompt[:50]}...")
        
        chat_completion = self.client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                }
            ],
            model=self.model,
            temperature=temperature,
        )
        response = chat_completion.choices[0].message.content
        print(f"DEBUG: Groq Response: {response}")
        return response
