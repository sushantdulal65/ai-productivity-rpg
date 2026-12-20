import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key = os.environ["GEMINI_API_KEY"])
response = client.models.generate_content(
    model = "gemini-3.5-flash-lite",
    contents = "Classify this activity as deep work, shallow work, or wasted time: 'studied graph algorithms for 2 hours'"
)
print(response.text)