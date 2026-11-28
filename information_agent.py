"""Information Agent: retrieves intake instructions and what to bring (RAG over hospital info)."""


class InformationAgent:
    name = "Information Agent"

    def __init__(self, kb):
        self.kb = kb

    def get_info(self, dept, concern):
        # Retrieval restricted to the routed department + hospital-wide documents.
        chunks = self.kb.retrieve(f"{dept} intake instructions what to bring {concern}", dept=dept, top_k=4)
        instructions = [c["text"] for c in chunks if c["kind"] == "intake_instructions"]
        to_bring = [c["text"] for c in chunks if c["kind"] == "what_to_bring"]
        return {"instructions": instructions, "what_to_bring": to_bring}
