from fastapi import FastAPI
from pydantic import BaseModel
from app.dynamic_chatbot import DynamicIPPChatbot

app = FastAPI(title="Production Chatbot")
chatbot = DynamicIPPChatbot()

class ChatMessage(BaseModel):
    user_id: str
    message: str
    
    
    


@app.post("/chat")
async def chat(msg: ChatMessage):
    """
    Single endpoint to:
     - Collect user name/email
     - Ask dynamic questions via Groq
     - Return next question or final summary + meeting
    """
    return chatbot.process_message(msg.user_id, msg.message)
