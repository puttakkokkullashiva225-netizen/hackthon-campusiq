from agents.base_agent import BaseAgent
from services.groq_service import generate_study_plan
from datetime import datetime, timedelta, date


class AssignmentAgent(BaseAgent):
    def __init__(self):
        super().__init__("assignment_agent")

    def run(self):
        print(f"[AssignmentAgent] Running at {datetime.now()}")
        students = self.get_all_students()

        for student in students:
            student_id = student["id"]
            self._generate_study_plan(student_id)
            self._check_overdue(student_id)

    def _generate_study_plan(self, student_id: str):
        try:
            assignments = self.supabase.table("assignments")\
                .select("id, title, due_date, courses(name)")\
                .gte("due_date", datetime.now().isoformat())\
                .order("due_date", desc=False)\
                .execute()

            submissions = self.supabase.table("submissions")\
                .select("assignment_id")\
                .eq("student_id", student_id)\
                .execute()

            submitted_ids = [s["assignment_id"] for s in submissions.data]

            pending = [
                {
                    "title": a["title"],
                    "course": a["courses"]["name"] if a["courses"] else "Unknown",
                    "due_date": a["due_date"]
                }
                for a in assignments.data
                if a["id"] not in submitted_ids
            ]

            if not pending:
                return

            free_slots = []
            for i in range(7):
                day = date.today() + timedelta(days=i)
                free_slots.append({
                    "date": day.isoformat(),
                    "day": day.strftime("%A"),
                    "slots": ["9:00 AM", "2:00 PM", "7:00 PM"]
                })

            plan = generate_study_plan(pending, free_slots)

            week_start = date.today().isoformat()

            existing = self.supabase.table("study_plans")\
                .select("id")\
                .eq("student_id", student_id)\
                .eq("week_start", week_start)\
                .execute()

            if existing.data:
                self.supabase.table("study_plans")\
                    .update({
                        "plan_json": plan,
                        "generated_by_agent": True
                    })\
                    .eq("student_id", student_id)\
                    .eq("week_start", week_start)\
                    .execute()
            else:
                self.supabase.table("study_plans").insert({
                    "student_id": student_id,
                    "week_start": week_start,
                    "plan_json": plan,
                    "generated_by_agent": True
                }).execute()

            self.notify(
                student_id=student_id,
                title="Study plan updated",
                message=f"Your study plan for this week is ready — {len(pending)} assignments scheduled",
                type="agent"
            )

            self.log(
                student_id=student_id,
                trigger="scheduled_7_30am",
                action="study_plan_generated",
                result={"pending_assignments": len(pending)}
            )

        except Exception as e:
            print(f"[AssignmentAgent] Study plan error: {str(e)}")

    def _check_overdue(self, student_id: str):
        try:
            overdue = self.supabase.table("assignments")\
                .select("id, title, due_date")\
                .lt("due_date", datetime.now().isoformat())\
                .execute()

            submissions = self.supabase.table("submissions")\
                .select("assignment_id")\
                .eq("student_id", student_id)\
                .execute()

            submitted_ids = [s["assignment_id"] for s in submissions.data]

            missed = [
                a for a in overdue.data
                if a["id"] not in submitted_ids
            ]

            for assignment in missed:
                self.notify(
                    student_id=student_id,
                    title="Overdue assignment",
                    message=f"{assignment['title']} was due and not submitted",
                    type="assignment"
                )

            self.log(
                student_id=student_id,
                trigger="scheduled_7_30am",
                action="checked_overdue",
                result={"missed_assignments": len(missed)}
            )

        except Exception as e:
            print(f"[AssignmentAgent] Overdue check error: {str(e)}")


def run_assignment_agent():
    agent = AssignmentAgent()
    agent.run()