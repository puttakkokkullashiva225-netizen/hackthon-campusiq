from fastapi import APIRouter, HTTPException
from services.supabase_service import get_supabase
from models.schemas import FeePayment, HostelRequest

router = APIRouter()


@router.get("/fees/{student_id}")
async def get_fees(student_id: str):
    try:
        supabase = get_supabase()

        fees = supabase.table("fee_records")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("due_date", desc=False)\
            .execute()

        pending = [f for f in fees.data if f["status"] == "pending"]
        paid = [f for f in fees.data if f["status"] == "paid"]
        overdue = [f for f in fees.data if f["status"] == "overdue"]

        return {
            "fees": fees.data,
            "pending": pending,
            "paid": paid,
            "overdue": overdue,
            "total_pending": sum(f["amount"] for f in pending)
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/fees/pay")
async def pay_fee(data: FeePayment):
    try:
        supabase = get_supabase()

        fee = supabase.table("fee_records")\
            .select("*")\
            .eq("id", data.fee_id)\
            .eq("student_id", data.student_id)\
            .execute()

        if not fee.data:
            raise HTTPException(status_code=404, detail="Fee record not found")

        if fee.data[0]["status"] == "paid":
            raise HTTPException(status_code=400, detail="Already paid")

        from datetime import datetime
        response = supabase.table("fee_records")\
            .update({
                "status": "paid",
                "paid_at": datetime.now().isoformat()
            })\
            .eq("id", data.fee_id)\
            .execute()

        supabase.table("notifications").insert({
            "student_id": data.student_id,
            "title": "Fee payment successful",
            "message": f"Payment of ₹{fee.data[0]['amount']} confirmed",
            "type": "fee"
        }).execute()

        return {
            "message": "Fee paid successfully",
            "record": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/fees/seed/{student_id}")
async def seed_fees(student_id: str):
    try:
        supabase = get_supabase()

        from datetime import datetime, timedelta
        fees = [
            {
                "student_id": student_id,
                "amount": 45000,
                "due_date": (datetime.now() + timedelta(days=2)).isoformat(),
                "status": "pending",
                "description": "Semester tuition fee"
            },
            {
                "student_id": student_id,
                "amount": 8000,
                "due_date": (datetime.now() + timedelta(days=15)).isoformat(),
                "status": "pending",
                "description": "Hostel fee"
            },
            {
                "student_id": student_id,
                "amount": 2000,
                "due_date": (datetime.now() - timedelta(days=5)).isoformat(),
                "status": "overdue",
                "description": "Library fine"
            }
        ]

        supabase.table("fee_records").insert(fees).execute()

        return {"message": "Fee records seeded"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/hostel/{student_id}")
async def get_hostel_requests(student_id: str):
    try:
        supabase = get_supabase()

        requests = supabase.table("hostel_requests")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .execute()

        return {"requests": requests.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/hostel")
async def create_hostel_request(data: HostelRequest):
    try:
        supabase = get_supabase()

        response = supabase.table("hostel_requests").insert({
            "student_id": data.student_id,
            "type": data.type,
            "description": data.description,
            "status": "pending"
        }).execute()

        supabase.table("notifications").insert({
            "student_id": data.student_id,
            "title": "Hostel request submitted",
            "message": f"Your {data.type} request has been submitted",
            "type": "agent"
        }).execute()

        return {
            "message": "Request submitted",
            "request": response.data[0]
        }

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/notifications/{student_id}")
async def get_notifications(student_id: str):
    try:
        supabase = get_supabase()

        notifications = supabase.table("notifications")\
            .select("*")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .execute()

        return {"notifications": notifications.data}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/notifications/read/{notification_id}")
async def mark_read(notification_id: str):
    try:
        supabase = get_supabase()

        supabase.table("notifications")\
            .update({"read": True})\
            .eq("id", notification_id)\
            .execute()

        return {"message": "Marked as read"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))