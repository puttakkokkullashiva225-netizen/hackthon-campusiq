from fastapi import APIRouter, HTTPException
from services.supabase_service import get_supabase
from models.schemas import AssignmentCreate, SubmissionCreate, AttendanceCreate
import datetime

router = APIRouter()


@router.get("/dashboard/{student_id}")
async def get_dashboard(student_id: str, courses: str = None):
    try:
        supabase = get_supabase()

        profile = supabase.table("profiles")\
            .select("*")\
            .eq("id", student_id)\
            .execute()

        profile_data = profile.data[0] if profile.data else {}

        enrolled_courses = courses.split(",") if courses else []

        all_assignments = supabase.table("assignments")\
            .select("*, courses(name, code)")\
            .order("due_date", desc=False)\
            .execute()

        submissions = supabase.table("submissions")\
            .select("*")\
            .eq("student_id", student_id)\
            .execute()

        submitted_ids = [s["assignment_id"] for s in submissions.data]

        now = datetime.datetime.now(datetime.timezone.utc)

        pending = []
        for a in all_assignments.data:
            if a["id"] in submitted_ids:
                continue
            if enrolled_courses and a.get("courses"):
                course_name = a["courses"].get("name", "")
                if not any(ec.lower() in course_name.lower() or
                          course_name.lower() in ec.lower()
                          for ec in enrolled_courses):
                    continue
            try:
                due = datetime.datetime.fromisoformat(
                    a["due_date"].replace("Z", "+00:00")
                )
                if due > now:
                    pending.append(a)
            except:
                pending.append(a)

        attendance = supabase.table("attendance")\
            .select("*")\
            .eq("student_id", student_id)\
            .execute()

        total_classes = len(attendance.data)
        attended = len([a for a in attendance.data if a["status"] == "present"])
        attendance_pct = round((attended / total_classes * 100) if total_classes > 0 else 0)

        notifications = supabase.table("notifications")\
            .select("*")\
            .eq("student_id", student_id)\
            .eq("read", False)\
            .order("created_at", desc=True)\
            .limit(5)\
            .execute()

        agent_logs = supabase.table("agent_logs")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .limit(5)\
            .execute()

        return {
            "profile": profile_data,
            "pending_assignments": pending,
            "attendance_percentage": attendance_pct,
            "unread_notifications": notifications.data,
            "agent_activity": agent_logs.data
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/assignments/{student_id}")
async def get_assignments(student_id: str, courses: str = None):
    try:
        supabase = get_supabase()

        enrolled_courses = courses.split(",") if courses else []

        all_assignments = supabase.table("assignments")\
            .select("*, courses(name, code)")\
            .order("due_date", desc=False)\
            .execute()

        submissions = supabase.table("submissions")\
            .select("*")\
            .eq("student_id", student_id)\
            .execute()

        submitted_ids = [s["assignment_id"] for s in submissions.data]

        now = datetime.datetime.now(datetime.timezone.utc)

        result = []
        for a in all_assignments.data:
            if enrolled_courses and a.get("courses"):
                course_name = a["courses"].get("name", "")
                if not any(ec.lower() in course_name.lower() or
                          course_name.lower() in ec.lower()
                          for ec in enrolled_courses):
                    continue

            try:
                due = datetime.datetime.fromisoformat(
                    a["due_date"].replace("Z", "+00:00")
                )
                days_left = max(0, (due - now).days)
            except:
                days_left = 0

            submission = next(
                (s for s in submissions.data if s["assignment_id"] == a["id"]),
                None
            )

            result.append({
                **a,
                "submitted": a["id"] in submitted_ids,
                "submission": submission,
                "days_left": days_left
            })

        return {"assignments": result}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/assignments")
async def create_assignment(data: AssignmentCreate):
    try:
        supabase = get_supabase()

        response = supabase.table("assignments").insert({
            "course_id": data.course_id,
            "title": data.title,
            "description": data.description,
            "due_date": data.due_date.isoformat(),
            "max_marks": data.max_marks
        }).execute()

        return {
            "message": "Assignment created",
            "assignment": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/submit")
async def submit_assignment(data: SubmissionCreate):
    try:
        supabase = get_supabase()

        existing = supabase.table("submissions")\
            .select("*")\
            .eq("assignment_id", data.assignment_id)\
            .eq("student_id", data.student_id)\
            .execute()

        if existing.data:
            raise HTTPException(status_code=400, detail="Already submitted")

        response = supabase.table("submissions").insert({
            "assignment_id": data.assignment_id,
            "student_id": data.student_id,
            "file_url": data.file_url,
            "status": "submitted"
        }).execute()

        return {
            "message": "Submitted successfully",
            "submission": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/grades/{student_id}")
async def get_grades(student_id: str):
    try:
        supabase = get_supabase()

        submissions = supabase.table("submissions")\
            .select("*, assignments(title, max_marks, courses(name))")\
            .eq("student_id", student_id)\
            .eq("status", "graded")\
            .execute()

        total_marks = sum(s["grade"] or 0 for s in submissions.data)
        total_max = sum(
            s["assignments"]["max_marks"] or 100
            for s in submissions.data
            if s.get("assignments")
        )
        overall = round((total_marks / total_max * 100) if total_max > 0 else 0)

        return {
            "grades": submissions.data,
            "overall_percentage": overall
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/attendance/{student_id}")
async def get_attendance(student_id: str):
    try:
        supabase = get_supabase()

        attendance = supabase.table("attendance")\
            .select("*, courses(name, code)")\
            .eq("student_id", student_id)\
            .order("date", desc=True)\
            .execute()

        total = len(attendance.data)
        present = len([a for a in attendance.data if a["status"] == "present"])
        percentage = round((present / total * 100) if total > 0 else 0)

        return {
            "attendance": attendance.data,
            "total_classes": total,
            "attended": present,
            "percentage": percentage
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/attendance")
async def mark_attendance(data: AttendanceCreate):
    try:
        supabase = get_supabase()

        response = supabase.table("attendance").insert({
            "student_id": data.student_id,
            "course_id": data.course_id,
            "date": data.date,
            "status": data.status
        }).execute()

        return {
            "message": "Attendance marked",
            "record": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/courses")
async def get_courses():
    try:
        supabase = get_supabase()

        courses = supabase.table("courses")\
            .select("*")\
            .execute()

        return {"courses": courses.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))