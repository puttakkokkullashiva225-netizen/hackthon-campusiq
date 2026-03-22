import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def chat_with_groq(messages: list, system_prompt: str = None) -> str:
    try:
        formatted_messages = []
        
        if system_prompt:
            formatted_messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        formatted_messages.extend(messages)
        
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=formatted_messages,
            temperature=0.7,
            max_tokens=1024,
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"AI Error: {str(e)}"


def summarize_text(text: str) -> dict:
    system_prompt = """You are an academic assistant. 
    When given lecture text or notes, return a JSON with:
    - summary: clean structured summary
    - flashcards: list of {question, answer} objects (max 8)
    - exam_questions: list of possible exam questions (max 5)
    Only return valid JSON, nothing else."""
    
    messages = [{"role": "user", "content": f"Summarize this:\n\n{text}"}]
    
    response = chat_with_groq(messages, system_prompt)
    
    try:
        import json
        cleaned = response.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned)
    except:
        return {
            "summary": response,
            "flashcards": [],
            "exam_questions": []
        }


def generate_study_plan(assignments: list, free_slots: list) -> dict:
    system_prompt = """You are a study planner. Return ONLY a valid JSON object, no explanation, no markdown, no backticks.
The JSON must have this exact structure:
{
  "days": [
    {
      "date": "2026-03-22",
      "day": "Sunday",
      "tasks": [
        {
          "time": "9:00 AM - 10:30 AM",
          "subject": "Operating Systems",
          "topic": "Process Scheduling",
          "duration_mins": 90,
          "priority": "high"
        }
      ]
    }
  ]
}"""

    content = f"""Create a study plan for these assignments:
{assignments}

Available time slots for next 7 days:
{free_slots}

Return ONLY the JSON. No text before or after."""

    messages = [{"role": "user", "content": content}]

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content}
            ],
            temperature=0.3,
            max_tokens=2048,
        )

        raw = response.choices[0].message.content
        import json
        cleaned = raw.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(cleaned)

    except Exception as e:
        return {
            "days": [
                {
                    "date": free_slots[0]["date"] if free_slots else "2026-03-22",
                    "day": free_slots[0]["day"] if free_slots else "Sunday",
                    "tasks": [
                        {
                            "time": "9:00 AM - 10:30 AM",
                            "subject": a["course"],
                            "topic": a["title"],
                            "duration_mins": 90,
                            "priority": "high"
                        }
                        for a in assignments[:3]
                    ]
                }
            ]
        }
    system_prompt = """You are a study planner assistant.
    Given assignments with deadlines and free time slots,
    generate a day by day study plan.
    Return valid JSON only:
    {
      "days": [
        {
          "date": "YYYY-MM-DD",
          "day": "Monday",
          "tasks": [
            {
              "time": "9:00 AM - 10:30 AM",
              "subject": "subject name",
              "topic": "what to study",
              "duration_mins": 90,
              "priority": "high/medium/low"
            }
          ]
        }
      ]
    }"""
    
    messages = [{
        "role": "user",
        "content": f"Assignments: {assignments}\n\nFree slots: {free_slots}\n\nGenerate a study plan for this week."
    }]
    
    response = chat_with_groq(messages, system_prompt)
    
    try:
        import json
        cleaned = response.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned)
    except:
        return {"days": []}


def match_internships(student_skills: list, internships: list) -> list:
    system_prompt = """You are a career advisor.
    Given a student's skills and a list of internships,
    score each internship from 0-100 based on skill match.
    Return valid JSON only:
    {
      "matches": [
        {
          "internship_id": "id",
          "match_score": 85,
          "reason": "brief reason"
        }
      ]
    }"""
    
    messages = [{
        "role": "user", 
        "content": f"Student skills: {student_skills}\n\nInternships: {internships}"
    }]
    
    response = chat_with_groq(messages, system_prompt)
    
    try:
        import json
        cleaned = response.strip().replace("```json", "").replace("```", "")
        return json.loads(cleaned).get("matches", [])
    except:
        return []