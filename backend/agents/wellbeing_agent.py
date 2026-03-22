from agents.base_agent import BaseAgent
from datetime import datetime, date


class WellbeingAgent(BaseAgent):
    def __init__(self):
        super().__init__("wellbeing_agent")

    def run(self):
        print(f"[WellbeingAgent] Running at {datetime.now()}")
        students = self.get_all_students()

        for student in students:
            student_id = student["id"]
            self._check_screen_time(student_id)
            self._check_stress(student_id)
            self._send_break_reminder(student_id)

    def _check_screen_time(self, student_id: str):
        try:
            today = date.today().isoformat()

            record = self.supabase.table("screen_sessions")\
                .select("duration_mins")\
                .eq("student_id", student_id)\
                .eq("date", today)\
                .execute()

            if not record.data:
                return

            total_mins = record.data[0]["duration_mins"]

            if total_mins >= 240:
                self.notify(
                    student_id=student_id,
                    title="Screen time alert",
                    message=f"You have been on screen for {round(total_mins/60, 1)} hours today. Take a proper break.",
                    type="reminder"
                )

                self.log(
                    student_id=student_id,
                    trigger="interval_90mins",
                    action="screen_time_alert_sent",
                    result={"total_mins": total_mins}
                )

        except Exception as e:
            print(f"[WellbeingAgent] Screen time error: {str(e)}")

    def _check_stress(self, student_id: str):
        try:
            mood_logs = self.supabase.table("mood_logs")\
                .select("score")\
                .eq("student_id", student_id)\
                .order("logged_at", desc=True)\
                .limit(3)\
                .execute()

            if not mood_logs.data:
                return

            avg_score = sum(
                m["score"] for m in mood_logs.data
            ) / len(mood_logs.data)

            if avg_score <= 2:
                assignments = self.supabase.table("assignments")\
                    .select("id")\
                    .gte("due_date", datetime.now().isoformat())\
                    .execute()

                submissions = self.supabase.table("submissions")\
                    .select("assignment_id")\
                    .eq("student_id", student_id)\
                    .execute()

                submitted_ids = [
                    s["assignment_id"]
                    for s in submissions.data
                ]

                pending_count = len([
                    a for a in assignments.data
                    if a["id"] not in submitted_ids
                ])

                if pending_count >= 2:
                    self.notify(
                        student_id=student_id,
                        title="We see you are stressed",
                        message="You have multiple deadlines and low mood. Consider talking to a counselor or taking a short walk.",
                        type="reminder"
                    )

                    self.log(
                        student_id=student_id,
                        trigger="interval_90mins",
                        action="stress_alert_sent",
                        result={
                            "avg_mood": round(avg_score, 1),
                            "pending_assignments": pending_count
                        }
                    )

        except Exception as e:
            print(f"[WellbeingAgent] Stress check error: {str(e)}")

    def _send_break_reminder(self, student_id: str):
        try:
            reminders = [
                {
                    "student_id": student_id,
                    "type": "break",
                    "message": "You have been studying — take a 5 minute break",
                    "dismissed": False
                },
                {
                    "student_id": student_id,
                    "type": "water",
                    "message": "Drink a glass of water right now",
                    "dismissed": False
                },
                {
                    "student_id": student_id,
                    "type": "eyes",
                    "message": "20-20-20 rule — look 20 feet away for 20 seconds",
                    "dismissed": False
                }
            ]

            import random
            reminder = random.choice(reminders)

            self.supabase.table("reminders")\
                .insert(reminder)\
                .execute()

            self.log(
                student_id=student_id,
                trigger="interval_90mins",
                action="break_reminder_sent",
                result={"type": reminder["type"]}
            )

        except Exception as e:
            print(f"[WellbeingAgent] Break reminder error: {str(e)}")


def run_wellbeing_agent():
    agent = WellbeingAgent()
    agent.run()
