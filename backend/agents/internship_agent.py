from agents.base_agent import BaseAgent
from services.groq_service import match_internships
from datetime import datetime


class InternshipAgent(BaseAgent):
    def __init__(self):
        super().__init__("internship_agent")

    def run(self):
        print(f"[InternshipAgent] Running at {datetime.now()}")
        students = self.get_all_students()

        for student in students:
            student_id = student["id"]
            skills = student.get("skills", [])

            if not skills:
                continue

            self._match_and_notify(student_id, skills)

    def _match_and_notify(self, student_id: str, skills: list):
        try:
            internships = self.supabase.table("internships")\
                .select("*")\
                .execute()

            if not internships.data:
                return

            internship_list = [
                {
                    "id": i["id"],
                    "title": i["title"],
                    "company": i["company"],
                    "skills_required": i["skills_required"]
                }
                for i in internships.data
            ]

            matches = match_internships(skills, internship_list)

            good_matches = [
                m for m in matches
                if m.get("match_score", 0) >= 60
            ]

            if not good_matches:
                return

            existing_applications = self.supabase.table("applications")\
                .select("internship_id")\
                .eq("student_id", student_id)\
                .execute()

            applied_ids = [
                a["internship_id"]
                for a in existing_applications.data
            ]

            new_matches = [
                m for m in good_matches
                if m["internship_id"] not in applied_ids
            ]

            if not new_matches:
                return

            self.notify(
                student_id=student_id,
                title=f"{len(new_matches)} new internship matches",
                message=f"New opportunities matching your skills found. Check Career section.",
                type="internship"
            )

            self.log(
                student_id=student_id,
                trigger="scheduled_midnight",
                action="internship_matches_found",
                result={
                    "total_internships": len(internships.data),
                    "good_matches": len(good_matches),
                    "new_matches": len(new_matches)
                }
            )

        except Exception as e:
            print(f"[InternshipAgent] Match error: {str(e)}")


def run_internship_agent():
    agent = InternshipAgent()
    agent.run()