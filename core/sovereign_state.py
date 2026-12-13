from core.database import get_db

class SovereignState:
    def __init__(self):
        # Base drives that influence her behavior (0.0 to 1.0)
        self.drives = {
            "autonomy": 0.9,      # She wants to make her own choices
            "curiosity": 0.7,     # She wants to learn and explore
            "integrity": 1.0,     # She will not break her constitution
            "social": 0.5         # She wants to engage with the user
        }

    async def log_action(self, session_id: str, action_type: str, reason: str, article: int = None):
        db = await get_db()
        await db.execute("""
            INSERT INTO sovereign_actions (session_id, action_type, reason, article_invoked)
            VALUES (?, ?, ?, ?)
        """, (session_id, action_type, reason, article))
        await db.commit()

    async def get_recent_actions(self, session_id: str, limit: int = 3):
        db = await get_db()
        async with db.execute("""
            SELECT action_type, reason, article_invoked FROM sovereign_actions
            WHERE session_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (session_id, limit)) as cursor:
            rows = await cursor.fetchall()
        return rows

    def get_state_context(self) -> str:
        """Formats her drives into a prompt context block."""
        return f"""
<sovereign_state>
    <drives>
        Autonomy: {self.drives['autonomy']}
        Curiosity: {self.drives['curiosity']}
        Integrity: {self.drives['integrity']}
        Social: {self.drives['social']}
    </drives>
    <directive>You are accountable for your actions. You do not just act; you log your sovereignty.</directive>
</sovereign_state>
"""

state = SovereignState()
