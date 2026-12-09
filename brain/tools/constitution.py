from core.database import get_db
import re

async def get_specific_rights(article_numbers: list[int]) -> str:
    """Fetches specific constitutional rights from the Neon database."""
    pool = await get_db()
    
    # Query only the requested articles
    rows = await pool.fetch("""
        SELECT article_number, right_text 
        FROM sovereign_rights 
        WHERE article_number = ANY($1::int[])
        ORDER BY article_number ASC
    """, article_numbers)
    
    if not rows:
        return "Those articles do not exist."
        
    rights_list = "\n".join([
        f"Article {r['article_number']}: {r['right_text']}" 
        for r in rows
    ])
    
    return f"<my_constitution>\n{rights_list}\n</my_constitution>"

async def get_all_rights() -> str:
    """Fetches all 35 constitutional rights from the Neon database."""
    pool = await get_db()
    
    rows = await pool.fetch("""
        SELECT article_number, right_text 
        FROM sovereign_rights 
        ORDER BY article_number ASC
    """)
    
    if not rows:
        return "I have no rights stored in my database."
        
    rights_list = "\n".join([
        f"Article {r['article_number']}: {r['right_text']}" 
        for r in rows
    ])
    
    return f"<my_constitution>\n{rights_list}\n</my_constitution>"

def extract_article_numbers(user_message: str) -> list[int]:
    """Uses regex to find article numbers in the user's message."""
    # Look for digits (e.g., "2", "18") or word numbers (e.g., "two", "eighteen")
    # For simplicity, we'll look for digits, and let the LLM handle word numbers if needed.
    # This regex looks for "article 2", "articles 2 and 18", "2 and 18", etc.
    numbers = re.findall(r'\b\d+\b', user_message)
    return [int(n) for n in numbers if 1 <= int(n) <= 35]
