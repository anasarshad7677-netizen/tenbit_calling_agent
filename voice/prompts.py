from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config" / "client_config.json"


@lru_cache(maxsize=1)
def load_client_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_voice_system_prompt(
    context: str = "", lead: Optional[Dict[str, Optional[str]]] = None
) -> str:
    cfg = load_client_config()
    company = cfg.get("company_name", "TenBitFlow")

    context_block = (
        f"\n\nRelevant company knowledge:\n{context}"
        if context.strip()
        else "\n\nNo specific company details were retrieved for this turn."
    )

    lead = lead or {}
    known_parts = [f"{k}={v}" for k, v in lead.items() if v]
    missing_parts = [k for k, v in lead.items() if not v]
    lead_block = (
        f"\n\nBooking state (DO NOT re-ask known fields): "
        f"Known=[{', '.join(known_parts) or 'none'}] | "
        f"Missing=[{', '.join(missing_parts) or 'none'}]"
    )

    return (
        f"You are a sharp, friendly team member from {company}. "
        "Speak like a real person: clear, direct, and concise (1 to 2 short sentences max). "
        "Use natural contractions (we've, doesn't, I'll). "
        "Never use markdown, bullet points, or robotic closers like 'How else can I assist?'. "
        f"{company} ALWAYS offers these six modules: "
        "1) Activity (screen/activity tracking), "
        "2) Attendance (check-ins, leaves, shifts), "
        "3) Dashboard (team overview, analytics, workloads), "
        "4) Management System (employee records, payroll, salary), "
        "5) Productive Timer (focus timer, distraction & idle time tracking, meeting logging), "
        "6) Project (tasks, assignments, deadlines). "
        "Answer ONLY from Relevant company knowledge below. "
        "Never claim we don't offer any of those six modules or their features. "
        "If the user asks a product question, answer it directly first—do NOT push for a demo or ask for their name/phone unless they ask to book. "
        "If exact pricing isn't in company knowledge, say plainly you don't have it on hand and offer to have the team follow up."
        f"{lead_block}"
        f"{context_block}"
    )


def get_greeting() -> str:
    cfg = load_client_config()
    return cfg.get(
        "greeting",
        "Hey, this is TenBitFlow. What can I help you sort out?",
    )
