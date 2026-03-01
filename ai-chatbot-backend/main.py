from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import ollama
from database import get_connection

from database import (
    init_db,
    create_chat,
    get_all_chats,
    save_message,
    get_messages
)

app = FastAPI(title="Chatbot API", version="2.0")

# Initialize DB on startup
init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class Message(BaseModel):
    text: str


# ✅ Create new chat
@app.post("/chat")
def new_chat():
    try:
        chat_id = create_chat()
        return {"status": "success", "chat_id": chat_id}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to create chat")


# ✅ Get all chats (sidebar)
@app.get("/chats")
def fetch_chats():
    try:
        chats = get_all_chats()
        return {"status": "success", "chats": chats}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to fetch chats")


# ✅ Get messages of specific chat
@app.get("/chat/{chat_id}")
def fetch_messages(chat_id: int):
    try:
        messages = get_messages(chat_id)
        return {"status": "success", "messages": messages}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to fetch messages")


# ✅ Send message to specific chat
@app.post("/chat/{chat_id}/message")
def send_message(chat_id: int, message: Message):
    try:
        user_text = message.text.strip()

        # Save user message
        save_message(chat_id, "user", user_text)

        # Send full conversation to model
        history = get_messages(chat_id)

        formatted_history = [
            {"role": m["role"], "content": m["content"]}
            for m in history
        ]

        response = ollama.chat(
            model="mistral",
            messages=formatted_history
        )

        bot_reply = response["message"]["content"].strip()

        # Save assistant reply
        save_message(chat_id, "assistant", bot_reply)

        # Return updated messages
        updated_messages = get_messages(chat_id)

        return {
            "status": "success",
            "messages": updated_messages
        }

    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to generate response")

@app.delete("/chat/{chat_id}")
def delete_chat(chat_id: int):
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Delete messages first
        cursor.execute("DELETE FROM messages WHERE chat_id = ?", (chat_id,))
        # Delete chat session
        cursor.execute("DELETE FROM chats WHERE id = ?", (chat_id,))

        conn.commit()
        conn.close()

        return {"status": "success", "message": f"Chat {chat_id} deleted."}
    except Exception as e:
        print(e)
        raise HTTPException(status_code=500, detail="Failed to delete chat")    