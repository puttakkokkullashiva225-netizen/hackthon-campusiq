from services.supabase_service import get_supabase
from services.groq_service import chat_with_groq


def search_notes(student_id: str, query: str) -> list:
    try:
        supabase = get_supabase()

        results = supabase.table("notes")\
            .select("title, content_text")\
            .eq("student_id", student_id)\
            .text_search("search_vector", query)\
            .limit(3)\
            .execute()

        return results.data if results.data else []

    except Exception as e:
        print(f"[RAG] Search error: {str(e)}")
        return []


def build_context(notes: list) -> tuple:
    if not notes:
        return "", []

    context = ""
    sources = []

    for note in notes:
        title = note.get("title", "Unknown")
        content = note.get("content_text", "")

        if content:
            context += f"\n---\nFrom '{title}':\n{content[:500]}\n"
            sources.append(title)

    return context, sources


def get_chat_history(session_id: str) -> list:
    try:
        supabase = get_supabase()

        messages = supabase.table("chat_messages")\
            .select("role, content")\
            .eq("session_id", session_id)\
            .order("created_at", desc=False)\
            .limit(10)\
            .execute()

        return [
            {"role": m["role"], "content": m["content"]}
            for m in messages.data
        ]

    except Exception as e:
        print(f"[RAG] History error: {str(e)}")
        return []


def run_rag_chat(
    student_id: str,
    session_id: str,
    message: str,
    student_name: str = "Student"
) -> dict:
    try:
        notes = search_notes(student_id, message)
        context, sources = build_context(notes)
        history = get_chat_history(session_id)

        if context:
            system_prompt = f"""You are CampusIQ AI — a smart academic assistant for {student_name}.
You have access to the student's personal notes and lecture summaries.
Use the context below to answer accurately and specifically.
Be concise, clear and helpful. Reference specific details from their notes.

Context from student notes:
{context}"""
        else:
            system_prompt = f"""You are CampusIQ AI — a smart academic assistant for {student_name}.
No personal notes found for this query — answer from general academic knowledge.
Be concise, clear and helpful."""

        history.append({"role": "user", "content": message})

        response = chat_with_groq(history, system_prompt)

        return {
            "response": response,
            "sources": sources,
            "used_notes": len(sources) > 0
        }

    except Exception as e:
        return {
            "response": f"Error: {str(e)}",
            "sources": [],
            "used_notes": False
        }