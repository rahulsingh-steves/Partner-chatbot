import os
import litellm

model = os.getenv("MODEL_NAME")

res = litellm.completion(
    model=model,
    messages=[{"role": "user", "content": "Say hello in JSON"}],
)

print(res.choices[0].message["content"])
