from agents.base_agent import BaseAgent
from datetime import datetime, timedelta


class NotificationAgent(BaseAgent):
    def __init__(self):
        super().__init__("notification_agent")

    def run(self):
        print(f"[NotificationAgent] Running at {datetime.now()}")
        students = self.get_all_students()

        for student in students:
            student_id = student["id"]
            self._check_deadlines(student_id)
            self._check_fees(student_id)

    def _check_deadlines(self, student_id: str):
        try:
            now = datetime.now()
            in_72_hours = (now + timedelta(hours=72)).isoformat()

            assignments = self.supabase.table("assignments")\
                .select("*, courses(name)")\
                .lte("due_date", in_72_hours)\
                .gte("due_date", now.isoformat())\
                .execute()

            submissions = self.supabase.table("submissions")\
                .select("assignment_id")\
                .eq("student_id", student_id)\
                .execute()

            submitted_ids = [s["assignment_id"] for s in submissions.data]

            for assignment in assignments.data:
                if assignment["id"] not in submitted_ids:
                    due = datetime.fromisoformat(assignment["due_date"])
                    hours_left = round((due - now).total_seconds() / 3600)

                    self.notify(
                        student_id=student_id,
                        title=f"Deadline in {hours_left} hours",
                        message=f"{assignment['title']} is due soon",
                        type="assignment"
                    )

            self.log(
                student_id=student_id,
                trigger="scheduled_7am",
                action="checked_deadlines",
                result={"assignments_checked": len(assignments.data)}
            )

        except Exception as e:
            print(f"[NotificationAgent] Deadline check error: {str(e)}")

    def _check_fees(self, student_id: str):
        try:
            in_3_days = (datetime.now() + timedelta(days=3)).isoformat()

            fees = self.supabase.table("fee_records")\
                .select("*")\
                .eq("student_id", student_id)\
                .eq("status", "pending")\
                .lte("due_date", in_3_days)\
                .execute()

            for fee in fees.data:
                self.notify(
                    student_id=student_id,
                    title="Fee payment reminder",
                    message=f"₹{fee['amount']} due for {fee['description']}",
                    type="fee"
                )

            self.log(
                student_id=student_id,
                trigger="scheduled_7am",
                action="checked_fees",
                result={"fees_due": len(fees.data)}
            )

        except Exception as e:
            print(f"[NotificationAgent] Fee check error: {str(e)}")


def run_notification_agent():
    agent = NotificationAgent()
    agent.run()