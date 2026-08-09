# pip install fastapi uvicorn groq
# pip install streamlit requests

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
from pydantic import BaseModel

from langGraphAgent import multiAgentAgent

app = FastAPI()

# Enable CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root(): 
    client = Groq(
        api_key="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"
    ) 
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": "What is air bus",
            }
        ],
        model="llama-3.3-70b-versatile",
    ) 
    return {"Response": chat_completion.choices[0].message.content}

# User Prompt

class Message(BaseModel):
    content: str

@app.post("/userprompt")
def read_root1(message: Message): 
    client = Groq(
        api_key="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"
    ) 
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": message.content,
            }
        ],
        model="llama-3.3-70b-versatile",
    ) 
    return {"Response": chat_completion.choices[0].message.content}

#uvicorn api:app --reload

@app.post("/agent")
def agent(message: Message):
    response = multiAgentAgent(message.content)
    return {"Response": response}