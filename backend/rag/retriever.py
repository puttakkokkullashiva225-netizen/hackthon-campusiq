from services.supabase_service import get_supabase


def retrieve_relevant_notes(student_id: str, query: str, limit: int = 3) -> list:
    try:
        supabase = get_supabase()

        results = supabase.table("notes")\
            .select("id, title, content_text, courses(name)")\
            .eq("student_id", student_id)\
            .text_search("search_vector", query)\
            .limit(limit)\
            .execute()

        return results.data if results.data else []

    except Exception as e:
        print(f"[Retriever] Error: {str(e)}")
        return []


def retrieve_by_course(student_id: str, course_id: str) -> list:
    try:
        supabase = get_supabase()

        results = supabase.table("notes")\
            .select("*")\
            .eq("student_id", student_id)\
            .eq("course_id", course_id)\
            .order("created_at", desc=True)\
            .execute()

        return results.data if results.data else []

    except Exception as e:
        print(f"[Retriever] Course error: {str(e)}")
        return []


def retrieve_recent_notes(student_id: str, limit: int = 5) -> list:
    try:
        supabase = get_supabase()

        results = supabase.table("notes")\
            .select("id, title, created_at, courses(name)")\
            .eq("student_id", student_id)\
            .order("created_at", desc=True)\
            .limit(limit)\
            .execute()

        return results.data if results.data else []

    except Exception as e:
        print(f"[Retriever] Recent error: {str(e)}")
        return []
