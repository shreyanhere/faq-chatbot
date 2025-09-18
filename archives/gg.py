from openai import OpenAI

client = OpenAI(
    api_key="xxxx",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

chat_completion = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[
        {"role": "user", "content": "hi how are you?"}
    ],
)

print(chat_completion.choices[0].message.content)
