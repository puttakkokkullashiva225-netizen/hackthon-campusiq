from agents.base_agent import BaseAgent
from services.groq_service import summarize_text
from datetime import datetime


class SummarizerAgent(BaseAgent):
    def __init__(self):
        super().__init__("summarizer_agent")

    def run(self):
        print(f"[SummarizerAgent] Running at {datetime.now()}")
        self._summarize_unsummarized_notes()

    def _summarize_unsummarized_notes(self):
        try:
            notes = self.supabase.table("notes")\
                .select("*")\
                .neq("content_text", "")\
                .is_("summarized", None)\
                .limit(10)\
                .execute()

            for note in notes.data:
                self._process_note(note)

        except Exception as e:
            print(f"[SummarizerAgent] Error: {str(e)}")

    def _process_note(self, note: dict):
        try:
            content = note.get("content_text", "")
            if not content or len(content) < 100:
                return

            result = summarize_text(content)

            self.supabase.table("notes")\
                .update({
                    "summarized": True
                })\
                .eq("id", note["id"])\
                .execute()

            student_id = note["student_id"]

            self.supabase.table("notifications").insert({
                "student_id": student_id,
                "title": "Notes summarized",
                "message": f"AI created summary and flashcards for: {note['title']}",
                "type": "agent"
            }).execute()

            self.supabase.table("agent_logs").insert({
                "agent_name": self.name,
                "student_id": student_id,
                "trigger": "note_uploaded",
                "action": "summarized_note",
                "result": {
                    "note_id": note["id"],
                    "flashcards_count": len(result.get("flashcards", [])),
                    "exam_questions_count": len(result.get("exam_questions", []))
                }
            }).execute()

            print(f"[SummarizerAgent] Summarized: {note['title']}")

        except Exception as e:
            print(f"[SummarizerAgent] Note process error: {str(e)}")

    def summarize_single(self, note_id: str, student_id: str):
        try:
            note = self.supabase.table("notes")\
                .select("*")\
                .eq("id", note_id)\
                .execute()

            if not note.data:
                return {"error": "Note not found"}

            result = summarize_text(note.data[0]["content_text"])

            self.notify(
                student_id=student_id,
                title="Summary ready",
                message=f"Flashcards and summary ready for {note.data[0]['title']}",
                type="agent"
            )

            self.log(
                student_id=student_id,
                trigger="manual",
                action="summarized_single_note",
                result=result
            )

            return result

        except Exception as e:
            return {"error": str(e)}


def run_summarizer_agent():
    agent = SummarizerAgent()
    agent.run()