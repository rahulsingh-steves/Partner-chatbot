import os
import litellm
from dotenv import load_dotenv

load_dotenv()
litellm.set_verbose = True

print("KEY =", os.getenv("OPENAI_API_KEY"))

res = litellm.completion(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Say OK in JSON"}],
)

print(res.choices[0].message["content"])
