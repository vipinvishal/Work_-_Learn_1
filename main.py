from google import genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

topic = input("Enter the Blog topic: ")
length = input("Enter desired length (Short/Medium/Long): ")
tone = input("Enter tone (professional/casual/technical): ")

# Step 1: Validate the topic
validation_response = client.models.generate_content(
    model="gemini-2.0-flash",
    config=genai.types.GenerateContentConfig(
        system_instruction="You are a strict topic validator. Your only job is to determine if the input is a meaningful blog topic. If the input is random characters, gibberish, or nonsensical, respond with 'INVALID'. If it is a real subject someone would write a blog about, respond with 'VALID'. Do not explain your reasoning."
    ),
    contents=f"Topic to validate: '{topic}'"
)

if "VALID" in validation_response.text.strip().upper() and "INVALID" not in validation_response.text.strip().upper():
    # Step 2: Generate the blog if valid
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        config=genai.types.GenerateContentConfig(
            system_instruction="You are a professional blog writer"),
        contents=f"write a {length} blog post on {topic} in a {tone} tone"
    )
    print("\n--- Generated Blog Post ---\n")
    print(response.text)
else:
    print("\nError: Please enter the correct topic. The provided input does not seem like a valid blog subject.")