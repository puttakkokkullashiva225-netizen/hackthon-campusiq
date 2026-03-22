from agents.base_agent import BaseAgent
from datetime import datetime, timedelta


class FeeAgent(BaseAgent):
    def __init__(self):
        super().__init__("fee_agent")

    def run(self):
        print(f"[FeeAgent] Running at {datetime.now()}")
        students = self.get_all_students()

        for student in students:
            student_id = student["id"]
            self._check_pending_fees(student_id)
            self._mark_overdue_fees(student_id)

    def _check_pending_fees(self, student_id: str):
        try:
            now = datetime.now()
            in_7_days = (now + timedelta(days=7)).isoformat()

            fees = self.supabase.table("fee_records")\
                .select("*")\
                .eq("student_id", student_id)\
                .eq("status", "pending")\
                .lte("due_date", in_7_days)\
                .execute()

            for fee in fees.data:
                due = datetime.fromisoformat(fee["due_date"])
                days_left = (due - now).days

                if days_left <= 1:
                    urgency = "URGENT — due tomorrow"
                elif days_left <= 3:
                    urgency = f"due in {days_left} days"
                else:
                    urgency = f"due in {days_left} days"

                self.notify(
                    student_id=student_id,
                    title=f"Fee reminder — {urgency}",
                    message=f"₹{fee['amount']} for {fee['description']}",
                    type="fee"
                )

            self.log(
                student_id=student_id,
                trigger="scheduled_8am",
                action="checked_pending_fees",
                result={"fees_found": len(fees.data)}
            )

        except Exception as e:
            print(f"[FeeAgent] Pending check error: {str(e)}")

    def _mark_overdue_fees(self, student_id: str):
        try:
            now = datetime.now().isoformat()

            overdue = self.supabase.table("fee_records")\
                .select("*")\
                .eq("student_id", student_id)\
                .eq("status", "pending")\
                .lt("due_date", now)\
                .execute()

            for fee in overdue.data:
                self.supabase.table("fee_records")\
                    .update({"status": "overdue"})\
                    .eq("id", fee["id"])\
                    .execute()

                self.notify(
                    student_id=student_id,
                    title="Fee overdue",
                    message=f"₹{fee['amount']} for {fee['description']} is now overdue",
                    type="fee"
                )

            self.log(
                student_id=student_id,
                trigger="scheduled_8am",
                action="marked_overdue_fees",
                result={"overdue_count": len(overdue.data)}
            )

        except Exception as e:
            print(f"[FeeAgent] Overdue mark error: {str(e)}")


def run_fee_agent():
    agent = FeeAgent()
    agent.run()