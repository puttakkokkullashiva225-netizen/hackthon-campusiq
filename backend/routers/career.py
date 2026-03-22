from fastapi import APIRouter, HTTPException
from services.supabase_service import get_supabase
from services.groq_service import match_internships
from models.schemas import ApplicationCreate, ResumeUpdate

router = APIRouter()


@router.get("/internships/{student_id}")
async def get_matched_internships(student_id: str):
    try:
        supabase = get_supabase()

        profile = supabase.table("profiles")\
            .select("skills, branch, year")\
            .eq("id", student_id)\
            .execute()

        if not profile.data:
            raise HTTPException(status_code=404, detail="Profile not found")

        student_skills = profile.data[0].get("skills", [])

        internships = supabase.table("internships")\
            .select("*")\
            .execute()

        if not internships.data:
            return {"internships": []}

        internship_list = [
            {
                "id": i["id"],
                "title": i["title"],
                "company": i["company"],
                "skills_required": i["skills_required"]
            }
            for i in internships.data
        ]

        matches = match_internships(student_skills, internship_list)

        matched_ids = {m["internship_id"]: m for m in matches}

        result = []
        for internship in internships.data:
            match_info = matched_ids.get(internship["id"], {})
            result.append({
                **internship,
                "match_score": match_info.get("match_score", 0),
                "match_reason": match_info.get("reason", "")
            })

        result.sort(key=lambda x: x["match_score"], reverse=True)

        return {"internships": result}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/internships/all")
async def get_all_internships():
    try:
        supabase = get_supabase()

        internships = supabase.table("internships")\
            .select("*")\
            .execute()

        return {"internships": internships.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/apply")
async def apply_internship(data: ApplicationCreate):
    try:
        supabase = get_supabase()

        existing = supabase.table("applications")\
            .select("*")\
            .eq("student_id", data.student_id)\
            .eq("internship_id", data.internship_id)\
            .execute()

        if existing.data:
            raise HTTPException(status_code=400, detail="Already applied")

        response = supabase.table("applications").insert({
            "student_id": data.student_id,
            "internship_id": data.internship_id,
            "status": "applied"
        }).execute()

        supabase.table("notifications").insert({
            "student_id": data.student_id,
            "title": "Application submitted",
            "message": "Your internship application was submitted successfully",
            "type": "internship"
        }).execute()

        return {
            "message": "Applied successfully",
            "application": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/applications/{student_id}")
async def get_applications(student_id: str):
    try:
        supabase = get_supabase()

        applications = supabase.table("applications")\
            .select("*, internships(title, company, location, stipend)")\
            .eq("student_id", student_id)\
            .order("applied_at", desc=True)\
            .execute()

        return {"applications": applications.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/resume/{student_id}")
async def get_resume(student_id: str):
    try:
        supabase = get_supabase()

        resume = supabase.table("resumes")\
            .select("*")\
            .eq("student_id", student_id)\
            .execute()

        return {"resume": resume.data[0] if resume.data else None}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/resume")
async def save_resume(data: ResumeUpdate):
    try:
        supabase = get_supabase()

        existing = supabase.table("resumes")\
            .select("*")\
            .eq("student_id", data.student_id)\
            .execute()

        if existing.data:
            response = supabase.table("resumes")\
                .update({"content": data.content})\
                .eq("student_id", data.student_id)\
                .execute()
        else:
            response = supabase.table("resumes").insert({
                "student_id": data.student_id,
                "content": data.content
            }).execute()

        return {
            "message": "Resume saved",
            "resume": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/resume/generate/{student_id}")
async def generate_resume(student_id: str):
    try:
        supabase = get_supabase()

        profile = supabase.table("profiles")\
            .select("*")\
            .eq("id", student_id)\
            .execute()

        if not profile.data:
            raise HTTPException(status_code=404, detail="Profile not found")

        from services.groq_service import chat_with_groq
        import json

        p = profile.data[0]

        system_prompt = """You are a resume writing expert.
Generate a professional resume in JSON format only.
Return this exact structure:
{
  "objective": "career objective text",
  "education": {"degree": "", "branch": "", "year": "", "gpa": ""},
  "skills": ["skill1", "skill2"],
  "projects": [{"name": "", "description": "", "tech": ""}],
  "achievements": ["achievement1"]
}"""

        messages = [{
            "role": "user",
            "content": f"Generate resume for: Name={p['name']}, Branch={p['branch']}, Year={p['year']}, GPA={p['gpa']}, Skills={p['skills']}"
        }]

        response = chat_with_groq(messages, system_prompt)
        cleaned = response.strip().replace("```json", "").replace("```", "")
        resume_content = json.loads(cleaned)

        supabase.table("resumes").upsert({
            "student_id": student_id,
            "content": resume_content
        }).execute()

        return {
            "message": "Resume generated",
            "resume": resume_content
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))