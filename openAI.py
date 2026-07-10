from groq import Groq
from config import apikey

client = Groq(api_key=apikey)

response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "user",
            "content": "Write an email to my boss for resignation."
        }
    ]
)

print(response.choices[0].message.content)