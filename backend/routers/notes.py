from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from services.supabase_service import get_supabase
from services.groq_service import summarize_text
from models.schemas import NoteCreate, NoteSearch
import uuid

router = APIRouter()


@router.post("/upload")
async def upload_note(
    student_id: str = Form(...),
    title: str = Form(...),
    course_id: str = Form(None),
    file: UploadFile = File(None),
    content_text: str = Form(None)
):
    try:
        supabase = get_supabase()
        file_url = None

        if file:
            file_bytes = await file.read()
            file_name = f"{uuid.uuid4()}_{file.filename}"

            supabase.storage.from_("notes").upload(
                file_name,
                file_bytes,
                {"content-type": file.content_type}
            )

            file_url = supabase.storage.from_("notes")\
                .get_public_url(file_name)

        response = supabase.table("notes").insert({
            "student_id": student_id,
            "course_id": course_id,
            "title": title,
            "content_text": content_text or "",
            "file_url": file_url,
            "file_type": file.content_type if file else "text"
        }).execute()

        return {
            "message": "Note uploaded successfully",
            "note": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/all/{student_id}")
async def get_notes(student_id: str):
    try:
        supabase = get_supabase()

        notes = supabase.table("notes")\
            .select("*, courses(name, code)")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .execute()

        return {"notes": notes.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/search")
async def search_notes(data: NoteSearch):
    try:
        supabase = get_supabase()

        results = supabase.table("notes")\
            .select("*")\
            .eq("student_id", data.student_id)\
            .text_search("search_vector", data.query)\
            .execute()

        return {"results": results.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/summarize/{note_id}")
async def summarize_note(note_id: str):
    try:
        supabase = get_supabase()

        note = supabase.table("notes")\
            .select("*")\
            .eq("id", note_id)\
            .execute()

        if not note.data:
            raise HTTPException(status_code=404, detail="Note not found")

        content = note.data[0].get("content_text", "")
        if not content:
            raise HTTPException(status_code=400, detail="No text content to summarize")

        result = summarize_text(content)

        return {
            "note_id": note_id,
            "summary": result.get("summary"),
            "flashcards": result.get("flashcards"),
            "exam_questions": result.get("exam_questions")
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{note_id}")
async def delete_note(note_id: str):
    try:
        supabase = get_supabase()

        supabase.table("notes")\
            .delete()\
            .eq("id", note_id)\
            .execute()

        return {"message": "Note deleted"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))