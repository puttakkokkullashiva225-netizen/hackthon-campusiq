from fastapi import APIRouter, HTTPException
from services.supabase_service import get_supabase
from models.schemas import MoodLog, ScreenTimeUpdate
from datetime import datetime, date

router = APIRouter()


@router.post("/mood")
async def log_mood(data: MoodLog):
    try:
        supabase = get_supabase()

        response = supabase.table("mood_logs").insert({
            "student_id": data.student_id,
            "score": data.score,
            "note": data.note,
            "logged_at": datetime.now().isoformat()
        }).execute()

        if data.score <= 2:
            supabase.table("notifications").insert({
                "student_id": data.student_id,
                "title": "We noticed you are feeling low",
                "message": "Take a break. Talk to someone. You got this.",
                "type": "reminder"
            }).execute()

        return {
            "message": "Mood logged",
            "log": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/mood/{student_id}")
async def get_mood_history(student_id: str):
    try:
        supabase = get_supabase()

        logs = supabase.table("mood_logs")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("logged_at", desc=True)\
            .limit(7)\
            .execute()

        return {"mood_logs": logs.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/screentime")
async def update_screen_time(data: ScreenTimeUpdate):
    try:
        supabase = get_supabase()

        today = date.today().isoformat()

        existing = supabase.table("screen_sessions")\
            .select("*")\
            .eq("student_id", data.student_id)\
            .eq("date", today)\
            .execute()

        if existing.data:
            current = existing.data[0]["duration_mins"]
            new_total = current + data.duration_mins

            supabase.table("screen_sessions")\
                .update({
                    "duration_mins": new_total,
                    "updated_at": datetime.now().isoformat()
                })\
                .eq("student_id", data.student_id)\
                .eq("date", today)\
                .execute()

            if new_total >= 240:
                supabase.table("notifications").insert({
                    "student_id": data.student_id,
                    "title": "Screen time alert",
                    "message": "You have been on screen for 4+ hours. Take a real break.",
                    "type": "reminder"
                }).execute()

            return {
                "message": "Screen time updated",
                "total_mins": new_total,
                "alert": new_total >= 240
            }

        else:
            supabase.table("screen_sessions").insert({
                "student_id": data.student_id,
                "date": today,
                "duration_mins": data.duration_mins
            }).execute()

            return {
                "message": "Screen time started",
                "total_mins": data.duration_mins,
                "alert": False
            }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/screentime/{student_id}")
async def get_screen_time(student_id: str):
    try:
        supabase = get_supabase()

        today = date.today().isoformat()

        record = supabase.table("screen_sessions")\
            .select("*")\
            .eq("student_id", student_id)\
            .eq("date", today)\
            .execute()

        total_mins = record.data[0]["duration_mins"] if record.data else 0
        hours = round(total_mins / 60, 1)
        alert = total_mins >= 240

        return {
            "date": today,
            "total_mins": total_mins,
            "total_hours": hours,
            "alert": alert,
            "percentage": round(min(total_mins / 240 * 100, 100))
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/reminders/{student_id}")
async def get_reminders(student_id: str):
    try:
        supabase = get_supabase()

        reminders = supabase.table("reminders")\
            .select("*")\
            .eq("student_id", student_id)\
            .eq("dismissed", False)\
            .order("created_at", desc=True)\
            .execute()

        return {"reminders": reminders.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/reminders/dismiss/{reminder_id}")
async def dismiss_reminder(reminder_id: str):
    try:
        supabase = get_supabase()

        supabase.table("reminders")\
            .update({"dismissed": True})\
            .eq("id", reminder_id)\
            .execute()

        return {"message": "Reminder dismissed"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/reminders/seed/{student_id}")
async def seed_reminders(student_id: str):
    try:
        supabase = get_supabase()

        reminders = [
            {
                "student_id": student_id,
                "type": "water",
                "message": "Drink water — stay hydrated",
                "dismissed": False
            },
            {
                "student_id": student_id,
                "type": "eyes",
                "message": "20-20-20 rule — look 20 feet away for 20 seconds",
                "dismissed": False
            },
            {
                "student_id": student_id,
                "type": "break",
                "message": "Stand up and stretch for 5 minutes",
                "dismissed": False
            },
            {
                "student_id": student_id,
                "type": "stress_check",
                "message": "How are you feeling? Log your mood",
                "dismissed": False
            }
        ]

        supabase.table("reminders").insert(reminders).execute()

        return {"message": "Reminders seeded"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))