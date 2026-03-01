"use client";

import { useState, useEffect } from "react";

/* ================= TYPES ================= */

interface Chat {
  id: number;
  created_at: string;
}

interface Message {
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
}

/* ========================================= */

export default function ChatPage() {
  const [chats, setChats] = useState<Chat[]>([]);
  const [currentChat, setCurrentChat] = useState<number | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);

  /* ================= LOAD CHATS ON MOUNT ================= */

  useEffect(() => {
    const loadChats = async () => {
      try {
        const res = await fetch("http://localhost:8000/chats");
        const data = await res.json();

        if (data.status === "success") {
          setChats(data.chats);
        }
      } catch (error) {
        console.error("Failed to load chats:", error);
      }
    };

    loadChats();
  }, []);

  /* ================= CREATE CHAT ================= */

  const createNewChat = async () => {
    try {
      const res = await fetch("http://localhost:8000/chat", {
        method: "POST",
      });

      const data = await res.json();

      if (data.status === "success") {
        setCurrentChat(data.chat_id);
        setMessages([]);

        // Reload chats safely
        const resChats = await fetch("http://localhost:8000/chats");
        const dataChats = await resChats.json();

        if (dataChats.status === "success") {
          setChats(dataChats.chats);
        }
      }
    } catch (error) {
      console.error("Failed to create chat:", error);
    }
  };

  /* ================= LOAD CHAT ================= */

  const loadChat = async (chatId: number) => {
    try {
      setCurrentChat(chatId);

      const res = await fetch(`http://localhost:8000/chat/${chatId}`);
      const data = await res.json();

      if (data.status === "success") {
        setMessages(data.messages);
      }
    } catch (error) {
      console.error("Failed to load chat:", error);
    }
  };

  /* ================= SEND MESSAGE ================= */

  const sendMessage = async () => {
    if (!input.trim() || !currentChat) return;

    try {
      setLoading(true);

      const res = await fetch(
        `http://localhost:8000/chat/${currentChat}/message`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ text: input }),
        }
      );

      const data = await res.json();

      if (data.status === "success") {
        setMessages(data.messages);
      }

      setInput("");
    } catch (error) {
      console.error("Failed to send message:", error);
    } finally {
      setLoading(false);
    }
  };

  /* ================= DELETE CHAT ================= */

  const deleteChat = async (chatId: number) => {
    if (!confirm("Are you sure you want to delete this chat?")) return;

    try {
      const res = await fetch(`http://localhost:8000/chat/${chatId}`, {
        method: "DELETE",
      });

      const data = await res.json();

      if (data.status === "success") {
        setChats((prev) => prev.filter((c) => c.id !== chatId));

        if (currentChat === chatId) {
          setCurrentChat(null);
          setMessages([]);
        }
      }
    } catch (error) {
      console.error("Failed to delete chat:", error);
    }
  };

  /* ================= UI ================= */

  return (
    <div className="flex h-screen">

      {/* SIDEBAR */}
      <div className="w-64 bg-gray-900 text-white p-4">
        <button
          onClick={createNewChat}
          className="w-full bg-blue-600 p-2 rounded mb-4"
        >
          + New Chat
        </button>

        {chats.map((chat, index) => (
          <div
            key={chat.id}
            className="flex justify-between items-center p-2 hover:bg-gray-700 rounded mb-1"
          >
            <span
              onClick={() => loadChat(chat.id)}
              className="cursor-pointer"
            >
              Chat {index + 1}
            </span>

            <button
              onClick={(e) => {
                e.stopPropagation();
                deleteChat(chat.id);
              }}
              className="ml-2 bg-red-600 px-2 py-1 text-sm rounded"
            >
              Delete
            </button>
          </div>
        ))}
      </div>

      {/* CHAT AREA */}
      <div className="flex-1 flex flex-col bg-gray-100 p-6">

        {/* Messages */}
        <div className="flex-1 overflow-y-auto bg-white p-4 rounded shadow">
          {messages.map((msg, index) => (
            <div
              key={index}
              className={`mb-3 ${
                msg.role === "user" ? "text-right" : "text-left"
              }`}
            >
              <span
                className={`inline-block px-4 py-2 rounded-2xl ${
                  msg.role === "user"
                    ? "bg-blue-500 text-white"
                    : "bg-gray-200 text-black"
                }`}
              >
                {msg.content}
              </span>
            </div>
          ))}

          {loading && <div>Typing...</div>}
        </div>

        {/* Input */}
        {currentChat && (
          <div className="flex mt-4">
            <input
              className="flex-1 p-3 border rounded"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Type your message..."
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            />
            <button
              onClick={sendMessage}
              className="ml-2 px-6 bg-blue-600 text-white rounded"
            >
              Send
            </button>
          </div>
        )}

      </div>
    </div>
  );
}