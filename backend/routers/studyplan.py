from fastapi import APIRouter, HTTPException
from services.supabase_service import get_supabase
from services.groq_service import generate_study_plan
from models.schemas import StudyPlanRequest
from datetime import datetime, date, timedelta

router = APIRouter()


@router.post("/generate")
async def generate_plan(data: StudyPlanRequest):
    try:
        supabase = get_supabase()

        assignments = supabase.table("assignments")\
            .select("title, due_date, courses(name)")\
            .gte("due_date", datetime.now().isoformat())\
            .order("due_date", desc=False)\
            .execute()

        submissions = supabase.table("submissions")\
            .select("assignment_id")\
            .eq("student_id", data.student_id)\
            .execute()

        submitted_ids = [s["assignment_id"] for s in submissions.data]

        pending = [
            {
                "title": a["title"],
                "course": a["courses"]["name"] if a.get("courses") else "Unknown",
                "due_date": a["due_date"]
            }
            for a in assignments.data
        ]

        if not pending:
            return {
                "message": "No pending assignments found",
                "plan": {"days": []},
                "week_start": date.today().isoformat()
            }

        free_slots = []
        for i in range(7):
            day = date.today() + timedelta(days=i)
            free_slots.append({
                "date": day.isoformat(),
                "day": day.strftime("%A"),
                "slots": ["9:00 AM", "2:00 PM", "7:00 PM"]
            })

        plan = generate_study_plan(pending, free_slots)

        week_start = data.week_start or date.today().isoformat()

        existing = supabase.table("study_plans")\
            .select("*")\
            .eq("student_id", data.student_id)\
            .eq("week_start", week_start)\
            .execute()

        if existing.data:
            response = supabase.table("study_plans")\
                .update({
                    "plan_json": plan,
                    "generated_by_agent": True
                })\
                .eq("student_id", data.student_id)\
                .eq("week_start", week_start)\
                .execute()
        else:
            response = supabase.table("study_plans").insert({
                "student_id": data.student_id,
                "week_start": week_start,
                "plan_json": plan,
                "generated_by_agent": True
            }).execute()

        supabase.table("agent_logs").insert({
            "agent_name": "assignment_agent",
            "student_id": data.student_id,
            "trigger": "manual_generate",
            "action": "study_plan_generated",
            "result": {"assignments_count": len(pending)}
        }).execute()

        return {
            "message": "Study plan generated",
            "plan": plan,
            "week_start": week_start
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{student_id}")
async def get_plan(student_id: str):
    try:
        supabase = get_supabase()

        today = date.today().isoformat()

        plan = supabase.table("study_plans")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .limit(1)\
            .execute()

        return {
            "plan": plan.data[0] if plan.data else None,
            "today": today
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/history/{student_id}")
async def get_plan_history(student_id: str):
    try:
        supabase = get_supabase()

        plans = supabase.table("study_plans")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .execute()

        return {"plans": plans.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))