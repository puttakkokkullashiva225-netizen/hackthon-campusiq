from services.supabase_service import get_supabase
from datetime import datetime


class BaseAgent:
    def __init__(self, name: str):
        self.name = name
        self.supabase = get_supabase()

    def log(self, student_id: str, trigger: str, action: str, result: dict):
        try:
            self.supabase.table("agent_logs").insert({
                "agent_name": self.name,
                "student_id": student_id,
                "trigger": trigger,
                "action": action,
                "result": result,
                "created_at": datetime.now().isoformat()
            }).execute()
        except Exception as e:
            print(f"[{self.name}] Log error: {str(e)}")

    def notify(self, student_id: str, title: str, message: str, type: str):
        try:
            self.supabase.table("notifications").insert({
                "student_id": student_id,
                "title": title,
                "message": message,
                "type": type,
                "read": False
            }).execute()
        except Exception as e:
            print(f"[{self.name}] Notify error: {str(e)}")

    def get_all_students(self):
        try:
            response = self.supabase.table("profiles")\
                .select("id, name, email, skills, branch, year")\
                .eq("role", "student")\
                .execute()
            return response.data
        except Exception as e:
            print(f"[{self.name}] Get students error: {str(e)}")
            return []

    def run(self):
        raise NotImplementedError("Each agent must implement run()")