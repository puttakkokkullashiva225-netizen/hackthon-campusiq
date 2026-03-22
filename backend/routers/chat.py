from fastapi import APIRouter, HTTPException
from services.supabase_service import get_supabase
from services.groq_service import chat_with_groq
from models.schemas import ChatMessageRequest, NewSessionRequest

router = APIRouter()


@router.post("/session")
async def create_session(data: NewSessionRequest):
    try:
        supabase = get_supabase()

        response = supabase.table("chat_sessions").insert({
            "student_id": data.student_id,
            "title": data.title
        }).execute()

        return {
            "message": "Session created",
            "session": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/sessions/{student_id}")
async def get_sessions(student_id: str):
    try:
        supabase = get_supabase()

        sessions = supabase.table("chat_sessions")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .execute()

        return {"sessions": sessions.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/history/{session_id}")
async def get_history(session_id: str):
    try:
        supabase = get_supabase()

        messages = supabase.table("chat_messages")\
            .select("*")\
            .eq("session_id", session_id)\
            .order("created_at", desc=False)\
            .execute()

        return {"messages": messages.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/send")
async def send_message(data: ChatMessageRequest):
    try:
        supabase = get_supabase()

        session_id = data.session_id
        if not session_id:
            session_response = supabase.table("chat_sessions").insert({
                "student_id": data.student_id,
                "title": data.message[:40]
            }).execute()
            session_id = session_response.data[0]["id"]

        supabase.table("chat_messages").insert({
            "session_id": session_id,
            "role": "user",
            "content": data.message
        }).execute()

        history_response = supabase.table("chat_messages")\
            .select("role, content")\
            .eq("session_id", session_id)\
            .order("created_at", desc=False)\
            .execute()

        history = [
            {"role": m["role"], "content": m["content"]}
            for m in history_response.data
        ]

        notes_response = supabase.table("notes")\
            .select("title, content_text")\
            .eq("student_id", data.student_id)\
            .execute()

        context = ""
        sources = []
        if notes_response.data:
            for note in notes_response.data:
                if note.get("content_text"):
                    context += f"\n---\n{note['title']}:\n{note['content_text']}\n"
                    sources.append(note["title"])

        system_prompt = f"""You are CampusIQ AI — a smart academic assistant.
You help students with their studies, assignments, and exam preparation.
Be concise, clear and helpful.

{"Context from student notes:" + context if context else "No notes uploaded yet — answer from general knowledge."}"""

        ai_response = chat_with_groq(history, system_prompt)

        supabase.table("chat_messages").insert({
            "session_id": session_id,
            "role": "assistant",
            "content": ai_response,
            "sources": sources
        }).execute()

        return {
            "session_id": session_id,
            "response": ai_response,
            "sources": sources
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    try:
        supabase = get_supabase()

        supabase.table("chat_messages")\
            .delete()\
            .eq("session_id", session_id)\
            .execute()

        supabase.table("chat_sessions")\
            .delete()\
            .eq("id", session_id)\
            .execute()

        return {"message": "Session deleted"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))