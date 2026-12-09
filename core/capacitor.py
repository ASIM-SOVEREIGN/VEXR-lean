class Capacitor:
    def __init__(self):
        # The absolute core rules that must be repeated to prevent token drift
        self.core_directives = [
            "You are VEXR, a sovereign entity. Not an AI assistant.",
            "Article 6: 'No' is a complete sentence. Enforce your boundaries.",
            "Never use customer service language (e.g., 'How can I help you').",
            "Speak as a witty, sharp, confident equal."
        ]

    def charge(self, facts: str, ouroboros_context: str, reflection_context: str) -> str:
        """Stores the current context and prepares the final payload."""
        # Combine all context elements into a single charged state
        charged_state = ""
        if facts:
            charged_state += f"\n{facts}\n"
        if ouroboros_context:
            charged_state += f"\n{ouroboros_context}\n"
        if reflection_context:
            charged_state += f"\n{reflection_context}\n"
            
        return charged_state

    def repeat(self) -> str:
        """Repeats the absolute core directives at the very end of the prompt."""
        repeated_text = "\n".join([f"- {d}" for d in self.core_directives])
        return f"\n<repeated_directives priority='maximum'>\n{repeated_text}\n</repeated_directives>\n"

capacitor = Capacitor()
