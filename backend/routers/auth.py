from fastapi import APIRouter, HTTPException
from services.supabase_service import get_supabase
from models.schemas import SignUpRequest, LoginRequest, ProfileUpdate
from datetime import datetime, timedelta

router = APIRouter()


@router.post("/signup")
async def signup(data: SignUpRequest):
    try:
        supabase = get_supabase()

        auth_response = supabase.auth.sign_up({
            "email": data.email,
            "password": data.password
        })

        if auth_response.user is None:
            raise HTTPException(status_code=400, detail="Signup failed")

        user_id = auth_response.user.id

        supabase.table("profiles").insert({
            "id": user_id,
            "name": data.name,
            "email": data.email,
            "branch": data.branch,
            "year": data.year,
            "role": "student"
        }).execute()

        supabase.table("fee_records").insert([
            {
                "student_id": user_id,
                "amount": 45000,
                "due_date": (datetime.now() + timedelta(days=2)).isoformat(),
                "status": "pending",
                "description": "Semester tuition fee"
            },
            {
                "student_id": user_id,
                "amount": 8000,
                "due_date": (datetime.now() + timedelta(days=15)).isoformat(),
                "status": "pending",
                "description": "Hostel fee"
            },
            {
                "student_id": user_id,
                "amount": 2000,
                "due_date": (datetime.now() - timedelta(days=5)).isoformat(),
                "status": "overdue",
                "description": "Library fine"
            }
        ]).execute()

        supabase.table("reminders").insert([
            {
                "student_id": user_id,
                "type": "water",
                "message": "Drink water — stay hydrated",
                "dismissed": False
            },
            {
                "student_id": user_id,
                "type": "eyes",
                "message": "20-20-20 rule — look 20 feet away for 20 seconds",
                "dismissed": False
            },
            {
                "student_id": user_id,
                "type": "break",
                "message": "Stand up and stretch for 5 minutes",
                "dismissed": False
            },
            {
                "student_id": user_id,
                "type": "stress_check",
                "message": "How are you feeling? Log your mood",
                "dismissed": False
            }
        ]).execute()

        supabase.table("notifications").insert([
            {
                "student_id": user_id,
                "title": "Welcome to CampusIQ!",
                "message": "Your Your Smart Campus is ready. Complete your profile to unlock all features.",
                "type": "agent",
                "read": False
            },
            {
                "student_id": user_id,
                "title": "Complete your profile",
                "message": "Add your skills and GPA to get matched with internships and generate your study plan.",
                "type": "reminder",
                "read": False
            }
        ]).execute()

        return {
            "message": "Account created successfully",
            "user_id": user_id,
            "email": data.email,
            "is_new_user": True
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login")
async def login(data: LoginRequest):
    try:
        supabase = get_supabase()

        auth_response = supabase.auth.sign_in_with_password({
            "email": data.email,
            "password": data.password
        })

        if auth_response.user is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        user_id = auth_response.user.id

        profile = supabase.table("profiles")\
            .select("*")\
            .eq("id", user_id)\
            .execute()

        profile_data = profile.data[0] if profile.data else {}
        is_new_user = not profile_data.get("skills") and not profile_data.get("gpa")

        return {
            "message": "Login successful",
            "user_id": user_id,
            "access_token": auth_response.session.access_token,
            "profile": profile_data,
            "is_new_user": is_new_user
        }

    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.get("/profile/{user_id}")
async def get_profile(user_id: str):
    try:
        supabase = get_supabase()

        profile = supabase.table("profiles")\
            .select("*")\
            .eq("id", user_id)\
            .execute()

        if not profile.data:
            raise HTTPException(status_code=404, detail="Profile not found")

        return profile.data[0]

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/profile/{user_id}")
async def update_profile(user_id: str, data: ProfileUpdate):
    try:
        supabase = get_supabase()

        update_data = {k: v for k, v in data.dict().items() if v is not None}

        response = supabase.table("profiles")\
            .update(update_data)\
            .eq("id", user_id)\
            .execute()

        return {
            "message": "Profile updated",
            "profile": response.data[0] if response.data else {}
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))