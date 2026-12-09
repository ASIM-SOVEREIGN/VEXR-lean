from core.database import get_db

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
