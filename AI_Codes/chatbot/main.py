from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from inference import chat
from typing import Optional, List, Dict, Any
import uuid

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class QuestionRequest(BaseModel):
    question: str
    age: Optional[int] = None
    language: str = "en"
    session_id: Optional[str] = None

# تخزين الذاكرة لكل جلسة: list of dicts {"question": str, "answer": str}
session_memories: Dict[str, List[Dict[str, str]]] = {}

@app.post("/ask")
async def ask(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question required")

    # إنشاء session_id إذا لم يكن موجوداً
    if request.session_id is None:
        request.session_id = str(uuid.uuid4())

    # استرجاع ذاكرة الجلسة
    memory = session_memories.get(request.session_id, [])

    # منع تكرار نفس السؤال حرفياً
    if memory and memory[-1]["question"] == request.question:
        repeat_msg_ar = "لقد سألت هذا السؤال للتو. هل تريد توضيحاً أكثر؟"
        repeat_msg_en = "You just asked that. Do you need more clarification?"
        return {"answer": repeat_msg_ar if request.language=="ar" else repeat_msg_en, "session_id": request.session_id}

    # استدعاء الدالة الرئيسية مع تمرير الذاكرة
    answer = chat(
        question=request.question,
        age_months=request.age,
        language=request.language,
        memory=memory
    )

    # تحديث الذاكرة بإضافة السؤال والإجابة الجديدة
    new_entry = {"question": request.question, "answer": answer}
    new_memory = memory + [new_entry]
    # الاحتفاظ بآخر 10 محادثات فقط
    session_memories[request.session_id] = new_memory[-10:]

    return {"answer": answer, "session_id": request.session_id}

@app.delete("/memory/{session_id}")
def clear_memory(session_id: str):
    if session_id in session_memories:
        del session_memories[session_id]
    return {"status": "cleared"}

@app.get("/")
def root():
    return {"message": "Baby Health Chatbot API - Enhanced with RAG, Anti-repetition (multi-answer exclusion), Franco support"}