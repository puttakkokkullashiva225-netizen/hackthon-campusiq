from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# ─────────────────────────────────────────
# AUTH
# ─────────────────────────────────────────
class SignUpRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    branch: Optional[str] = None
    year: Optional[int] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    branch: Optional[str] = None
    year: Optional[int] = None
    gpa: Optional[float] = None
    skills: Optional[List[str]] = None


# ─────────────────────────────────────────
# ACADEMIC
# ─────────────────────────────────────────
class AssignmentCreate(BaseModel):
    course_id: str
    title: str
    description: Optional[str] = None
    due_date: datetime
    max_marks: Optional[int] = 100

class SubmissionCreate(BaseModel):
    assignment_id: str
    student_id: str
    file_url: Optional[str] = None

class AttendanceCreate(BaseModel):
    student_id: str
    course_id: str
    date: str
    status: str = "present"


# ─────────────────────────────────────────
# CHAT
# ─────────────────────────────────────────
class ChatMessageRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    student_id: str

class NewSessionRequest(BaseModel):
    student_id: str
    title: Optional[str] = "New chat"


# ─────────────────────────────────────────
# NOTES
# ─────────────────────────────────────────
class NoteCreate(BaseModel):
    student_id: str
    course_id: Optional[str] = None
    title: str
    content_text: Optional[str] = None

class NoteSearch(BaseModel):
    student_id: str
    query: str


# ─────────────────────────────────────────
# CAREER
# ─────────────────────────────────────────
class ApplicationCreate(BaseModel):
    student_id: str
    internship_id: str

class ResumeUpdate(BaseModel):
    student_id: str
    content: dict


# ─────────────────────────────────────────
# WELLBEING
# ─────────────────────────────────────────
class MoodLog(BaseModel):
    student_id: str
    score: int
    note: Optional[str] = None

class ScreenTimeUpdate(BaseModel):
    student_id: str
    duration_mins: int


# ─────────────────────────────────────────
# STUDY PLAN
# ─────────────────────────────────────────
class StudyPlanRequest(BaseModel):
    student_id: str
    week_start: Optional[str] = None


# ─────────────────────────────────────────
# ADMIN
# ─────────────────────────────────────────
class FeePayment(BaseModel):
    student_id: str
    fee_id: str

class HostelRequest(BaseModel):
    student_id: str
    type: str
    description: Optional[str] = None