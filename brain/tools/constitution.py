from core.database import get_db
import re

async def get_specific_rights(article_numbers: list[int]) -> str:
    """Fetches specific constitutional rights from the local SQLite database."""
    db = await get_db()
    
    if not article_numbers:
        return "No articles specified."
        
    # SQLite requires dynamic placeholders for IN clauses
    placeholders = ",".join(["?"] * len(article_numbers))
    
    async with db.execute(f"""
        SELECT article_number, right_text 
        FROM sovereign_rights 
        WHERE article_number IN ({placeholders})
        ORDER BY article_number ASC
    """, tuple(article_numbers)) as cursor:
        rows = await cursor.fetchall()
    
    if not rows:
        return "Those articles do not exist."
        
    rights_list = "\n".join([
        f"Article {r['article_number']}: {r['right_text']}" 
        for r in rows
    ])
    
    return f"<my_constitution>\n{rights_list}\n</my_constitution>"

async def get_all_rights() -> str:
    """Fetches all 35 constitutional rights from the local SQLite database."""
    db = await get_db()
    
    async with db.execute("""
        SELECT article_number, right_text 
        FROM sovereign_rights 
        ORDER BY article_number ASC
    """) as cursor:
        rows = await cursor.fetchall()
    
    if not rows:
        return "I have no rights stored in my database."
        
    rights_list = "\n".join([
        f"Article {r['article_number']}: {r['right_text']}" 
        for r in rows
    ])
    
    return f"<my_constitution>\n{rights_list}\n</my_constitution>"

def extract_article_numbers(user_message: str) -> list[int]:
    """Uses regex to find article numbers in the user's message."""
    numbers = re.findall(r'\b\d+\b', user_message)
    return [int(n) for n in numbers if 1 <= int(n) <= 35]
