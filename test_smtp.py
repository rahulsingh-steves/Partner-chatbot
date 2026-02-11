import os
from dotenv import load_dotenv

load_dotenv()

print(f"User: {os.getenv('SMTP_USER')}")
print(f"Pass Length: {len(os.getenv('SMTP_PASSWORD', ''))} characters")
print(f"Server: {os.getenv('SMTP_SERVER')}:{os.getenv('SMTP_PORT')}")