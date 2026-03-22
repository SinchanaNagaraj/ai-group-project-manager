import os
from datetime import datetime
from groq import Groq
from hindsight_client import Hindsight
from dotenv import load_dotenv

load_dotenv()

# ── Config ────────────────────────────────────────────────────────────────────
HINDSIGHT_BASE_URL = os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.vectorize.io")
HINDSIGHT_API_KEY  = os.getenv("HINDSIGHT_API_KEY", "")
BANK_ID            = os.getenv("HINDSIGHT_BANK_ID", "group-project-manager")
GROQ_API_KEY       = os.getenv("GROQ_API_KEY", "")
MODEL              = "llama-3.3-70b-versatile"

TEAM_MEMBERS = ["Sinchana Nagaraj", "Keerthana N", "P Sahana"]


class ProjectManagerAgent:
    """
    AI Group Project Manager — Hindsight memory + Groq LLM.
    Uses the official hindsight-client SDK with async methods (aretain / arecall).
    """

    def __init__(self):
        self.memory = Hindsight(
            base_url=HINDSIGHT_BASE_URL,
            api_key=HINDSIGHT_API_KEY,
        )
        self.groq = Groq(api_key=GROQ_API_KEY)

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _llm(self, system: str, user: str) -> str:
        resp = self.groq.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user",   "content": user},
            ],
            max_tokens=800,
            temperature=0.4,
        )
        return resp.choices[0].message.content.strip()

    async def _recall_context(self, query: str) -> str:
        """Recall relevant memories using official async SDK method."""
        try:
            result = await self.memory.arecall(bank_id=BANK_ID, query=query)
            memories = result.results if hasattr(result, "results") else []
            if not memories:
                return "No prior project history found."
            return "\n".join(f"- {m.text}" for m in memories if hasattr(m, "text"))
        except Exception as e:
            return f"(Memory recall unavailable: {e})"

    async def _retain(self, content: str, context: str = "project") -> None:
        """Store a memory using official async SDK method."""
        try:
            await self.memory.aretain(
                bank_id=BANK_ID,
                content=content,
                context=context,
            )
        except Exception as e:
            print(f"[Hindsight retain warning] {e}")

    # ── Public API ────────────────────────────────────────────────────────────

    async def chat(self, user: str, message: str) -> str:
        context = await self._recall_context(message)

        system = f"""You are an AI Group Project Manager for a student team.
Team members: {', '.join(TEAM_MEMBERS)}.

Project memory recalled from Hindsight:
{context}

Use this memory to give accurate, personalised answers.
Reference specific tasks and decisions when relevant.
Be concise and helpful. Today: {datetime.utcnow().strftime('%Y-%m-%d')}."""

        response = self._llm(system=system, user=f"{user} asks: {message}")

        await self._retain(
            content=f"Chat from {user}: '{message}' — Agent replied: '{response[:200]}'",
            context="chat"
        )
        return response

    async def assign_task(self, assigned_to: str, task: str, deadline: str) -> str:
        await self._retain(
            content=(
                f"Task assigned to {assigned_to}: '{task}'. "
                f"Deadline: {deadline}. Status: PENDING. "
                f"Assigned on: {datetime.utcnow().strftime('%Y-%m-%d')}."
            ),
            context="task assignment"
        )

        context = await self._recall_context(f"tasks for {assigned_to}")
        system = f"""You are an AI Project Manager.
Prior tasks for {assigned_to} from Hindsight memory:
{context}
Acknowledge the new task warmly and mention any related pending tasks."""

        return self._llm(
            system=system,
            user=f"New task for {assigned_to}: '{task}', due {deadline}.",
        )

    async def log_decision(self, decision: str, made_by: str) -> str:
        await self._retain(
            content=(
                f"Team decision by {made_by} on {datetime.utcnow().strftime('%Y-%m-%d')}: "
                f"'{decision}'."
            ),
            context="team decision"
        )

        context = await self._recall_context("past team decisions")
        system = f"""You are an AI Project Manager.
Past decisions recalled from Hindsight memory:
{context}
Acknowledge the new decision. Flag any conflicts or related previous decisions."""

        return self._llm(
            system=system,
            user=f"{made_by} just decided: '{decision}'.",
        )

    async def get_project_status(self) -> str:
        context = await self._recall_context("all tasks decisions deadlines project progress")

        system = f"""You are an AI Project Manager.
Full project memory from Hindsight:
{context}

Produce a clear bullet-point project status report:
1. Pending tasks (owner, deadline)
2. Completed tasks
3. Key decisions made
4. Blockers or risks
Today: {datetime.utcnow().strftime('%Y-%m-%d')}."""

        return self._llm(system=system, user="Give me the full project status.")

    async def get_team_summary(self) -> str:
        context = await self._recall_context("team members tasks roles workload")

        system = f"""You are an AI Project Manager.
Project memory from Hindsight:
{context}

Summarise the current workload and role of each team member:
{', '.join(TEAM_MEMBERS)}.
Be specific — reference actual tasks from memory."""

        return self._llm(system=system, user="Summarise each team member's current workload.")
