from __future__ import annotations

import json
import os
import re
from typing import Dict, Iterator, List, Optional

import httpx

from rag.retriever import format_voice_context
from tools.booking_sheet import book_meeting
from voice.prompts import build_voice_system_prompt, get_greeting, load_client_config

OLLAMA_GENERATE_URL = os.getenv(
    "OLLAMA_GENERATE_URL", "http://127.0.0.1:11434/api/generate"
)

PRODUCT_KEYWORDS = {
    "productive timer": "Productive Timer",
    "manager dashboard": "Dashboard",
    "dashboard": "Dashboard",
    "management system": "Management System",
    "management": "Management System",
    "managemnet": "Management System",
    "payroll": "Management System",
    "salary": "Management System",
    "attendance": "Attendance",
    "activity": "Activity",
    "project": "Project",
}

FILLER_ONLY = {
    "ok", "okay", "and", "so", "um", "uh", "hmm", "yeah", "well", "right",
}

QUESTION_PREFIXES = (
    "what ", "how ", "why ", "can you ", "tell me ", "explain ",
    "check the functionality", "features of", "before giving my name",
    "difference between", "is it free", "was free",
)

CANCEL_PHRASES = (
    "don't want to book",
    "do not want to book",
    "cancel booking",
    "cancel the booking",
    "never mind",
    "forget the booking",
    "stop booking",
)

BANNED_NAME_WORDS = {
    "i", "me", "my", "name", "is", "am", "dont", "don't", "do", "not",
    "want", "wanna", "book", "booking", "demo", "module", "modules",
    "product", "products", "system", "to", "for", "from", "with",
    "available", "interested", "looking", "calling", "yes", "yeah",
    "no", "ok", "okay", "please", "thanks", "thank", "leave", "bye",
    "moment", "wait", "hold", "actually", "sorry", "hello", "hi",
    "email", "number", "phone", "call", "and", "all",
}

WORD_TO_DIGIT = {
    "zero": "0", "oh": "0",
    "one": "1",
    "two": "2", "to": "2", "too": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
}


def clean_for_tts(text: str) -> str:
    text = re.sub(r"\[SAVE_?BOOKING:.*$", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"#{1,6}\s*", " ", text)
    text = re.sub(r"[\*_~`]+", "", text)
    text = re.sub(r"https?://\S+", "", text)
    return " ".join(text.split())


def _extract_spoken_digits(text: str) -> str:
    """Extract digits from both numeric strings and spoken digit sequences."""
    tokens = re.findall(r"[A-Za-z0-9]+", text.lower())
    out: List[str] = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok == "double" and i + 1 < len(tokens) and tokens[i + 1] in WORD_TO_DIGIT:
            out.append(WORD_TO_DIGIT[tokens[i + 1]] * 2)
            i += 2
            continue
        if tok == "triple" and i + 1 < len(tokens) and tokens[i + 1] in WORD_TO_DIGIT:
            out.append(WORD_TO_DIGIT[tokens[i + 1]] * 3)
            i += 2
            continue
        if tok.isdigit():
            out.append(tok)
        elif tok in WORD_TO_DIGIT:
            out.append(WORD_TO_DIGIT[tok])
        i += 1
    return "".join(out)


def _build_generate_prompt(
    system_prompt: str, history: List[Dict[str, str]], user_text: str
) -> str:
    lines: List[str] = [system_prompt.strip(), "", "Conversation so far:"]
    for turn in history[-4:]:
        role = "Caller" if turn.get("role") == "user" else "Agent"
        lines.append(f"{role}: {turn.get('content', '')}")
    lines.append(f"Caller: {user_text}")
    lines.append("Agent:")
    return "\n".join(lines)


class CallingAgent:
    def __init__(self) -> None:
        self.cfg = load_client_config()
        self.model = self.cfg.get("llm_model", "qwen2.5:3b")
        self.history: List[Dict[str, str]] = []
        self.lead: Dict[str, Optional[str]] = {
            "name": None,
            "contact": None,
            "product": None,
            "preferred_time": None,
        }
        self._digit_buffer = ""
        self._booking_mode = False
        self._awaiting_confirm = False
        self._booking_saved = False
        self._client = httpx.Client(timeout=60.0)

        try:
            format_voice_context("TenBitFlow modules", top_k=1)
        except Exception:
            pass

    def close(self) -> None:
        self._client.close()

    def start_call(self) -> str:
        greeting = get_greeting()
        self.history = [{"role": "assistant", "content": greeting}]
        self.lead = {
            "name": None,
            "contact": None,
            "product": None,
            "preferred_time": None,
        }
        self._digit_buffer = ""
        self._booking_mode = False
        self._awaiting_confirm = False
        self._booking_saved = False
        return greeting

    def _extract_products(self, text_low: str) -> List[str]:
        found: List[str] = []
        for kw, module_name in PRODUCT_KEYWORDS.items():
            if kw in text_low and module_name not in found:
                found.append(module_name)
        return found

    def _is_question_or_info_turn(self, text_low: str) -> bool:
        if "?" in text_low:
            return True
        if any(p in text_low for p in QUESTION_PREFIXES):
            return True
        if any(w in text_low for w in ("functionality", "how it works", "what does", "features")):
            return True
        return False

    def _update_lead_state(self, user_text: str) -> List[str]:
        text_low = user_text.lower()

        # 1. Product extraction (only commit during booking or explicit selection)
        found_products = self._extract_products(text_low)
        is_selection = self._booking_mode or any(
            k in text_low for k in ("book", "buy", "demo", "add ", "include", "select", "schedule")
        )
        if found_products and is_selection and not self._is_question_or_info_turn(text_low):
            existing = [
                p.strip() for p in (self.lead["product"] or "").split(",") if p.strip()
            ]
            for mod in found_products:
                if mod not in existing:
                    existing.append(mod)
            self.lead["product"] = ", ".join(existing)

        # 2. Name extraction (always allowed if explicitly stated, even mid-flow)
        if not self._is_question_or_info_turn(text_low) and not any(
            p in text_low for p in CANCEL_PHRASES
        ):
            cleaned_for_name = re.sub(
                r"(?:my name is\s+)+", "my name is ", user_text, flags=re.IGNORECASE
            )
            name_match = re.search(
                r"(?:my name is|call me)\s+([A-Za-z]+(?:\s+[A-Za-z]+)?)",
                cleaned_for_name,
                flags=re.IGNORECASE,
            )
            if name_match:
                words = [
                    w for w in name_match.group(1).strip().split()
                    if w.lower() not in BANNED_NAME_WORDS
                ]
                if words:
                    self.lead["name"] = " ".join(words[:2]).title()
            elif self._booking_mode and not self.lead["name"]:
                stripped = re.sub(r"[^A-Za-z\s]", "", user_text).strip()
                raw_words = stripped.split()
                if 1 <= len(raw_words) <= 2 and not found_products:
                    if all(w.lower() not in BANNED_NAME_WORDS for w in raw_words):
                        self.lead["name"] = " ".join(raw_words).title()

        # 3. Contact (email or phone) — ONLY extract phone digits when we actually have name & product
        #    and we're inside booking mode (prevents "10-bit flow" or "team of 10" polluting the buffer!)
        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", user_text)
        if email_match:
            self.lead["contact"] = email_match.group(0)
            self._digit_buffer = ""
        elif self._booking_mode and self.lead["name"] and self.lead["product"]:
            is_time_only = bool(
                re.fullmatch(
                    r"\s*\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?)\.?\s*",
                    user_text,
                    flags=re.IGNORECASE,
                )
            )
            is_name_only = "my name is" in text_low or "call me" in text_low
            if not is_time_only and not is_name_only:
                digits = _extract_spoken_digits(user_text)
                if digits:
                    # Only append if we already have >= 3 digits buffered or user gave >= 4 digits
                    if len(digits) >= 10:
                        phone_match = re.search(r"(?:92|0)3\d{9}", digits)
                        self.lead["contact"] = phone_match.group(0) if phone_match else digits[:11]
                        self._digit_buffer = ""
                    elif len(digits) >= 3 or self._digit_buffer:
                        self._digit_buffer += digits
                        phone_match = re.search(r"(?:92|0)3\d{9}", self._digit_buffer)
                        if phone_match:
                            self.lead["contact"] = phone_match.group(0)
                            self._digit_buffer = ""
                        elif len(self._digit_buffer) >= 10:
                            self.lead["contact"] = self._digit_buffer[:11]
                            self._digit_buffer = ""

        # 4. Preferred time
        time_match = re.search(
            r"(\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?)"
            r"(?:\s*(?:to|-)\s*\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?))?"
            r"(?:\s+(?:today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|next week))?)",
            user_text,
            flags=re.IGNORECASE,
        )
        if time_match:
            self.lead["preferred_time"] = " ".join(time_match.group(1).rstrip(".").split())

        return found_products

    def _deterministic_booking_reply(
        self, user_text: str, newly_mentioned: List[str]
    ) -> Optional[str]:
        t = user_text.lower().strip().rstrip(".!?,")

        if t in FILLER_ONLY:
            return ""

        if any(p in t for p in CANCEL_PHRASES):
            self._booking_mode = False
            self._awaiting_confirm = False
            self._digit_buffer = ""
            self.lead["name"] = None
            return "No problem at all—I've paused the booking. What would you like to know?"

        if self._booking_mode and self._is_question_or_info_turn(t) and not self._awaiting_confirm:
            return None

        booking_triggers = ("book", "booking", "demo", "schedule", "callback", "call back", "buy")
        if any(bt in t for bt in booking_triggers) and not self._is_question_or_info_turn(t):
            self._booking_mode = True

        if not self._booking_mode:
            return None

        if self._awaiting_confirm:
            has_override = any(
                w in t for w in ("but ", "except", "change", "update", "email", "number", "add ", "wrong", "not ")
            )
            if not has_override and any(
                w in t for w in ("yes", "yeah", "yep", "confirm", "correct", "right", "go ahead", "sure")
            ):
                saved = self.save_booking(
                    name=self.lead["name"] or "Caller",
                    contact=self.lead["contact"] or "",
                    product=self.lead["product"] or "General",
                    preferred_time=self.lead["preferred_time"] or "",
                    notes="Booked via TenBitFlow agent",
                )
                self._booking_saved = True
                self._booking_mode = False
                self._awaiting_confirm = False
                print(f"[SYSTEM] Booking saved: {saved['status']}")
                return (
                    f"All set, {self.lead['name'] or 'thanks'}. "
                    f"I've booked your {self.lead['product'] or ''} demo for "
                    f"{self.lead['preferred_time']} and our team will reach you at {self.lead['contact']}."
                )
            elif any(w in t for w in ("no", "wrong", "change", "not")):
                self._awaiting_confirm = False
                return "No problem—what should I update?"

        prefix = (
            f"Noted {self.lead['product']}. "
            if newly_mentioned and self.lead["product"]
            else ""
        )

        if not self.lead["name"]:
            return f"{prefix}What name should I put the booking under?"
        if not self.lead["product"]:
            return f"Thanks {self.lead['name']}. Which module are you interested in?"
        if not self.lead["contact"]:
            if self._digit_buffer:
                return f"{prefix}I have {self._digit_buffer} so far—what are the rest of the digits?"
            return f"{prefix}Got your name, {self.lead['name']}. What phone number or email should our team reach you on?"
        if not self.lead["preferred_time"]:
            return f"{prefix}And what time works best for the demo or callback?"

        self._awaiting_confirm = True
        return (
            f"Just to confirm: {self.lead['name']}, {self.lead['product']}, "
            f"contact {self.lead['contact']}, at {self.lead['preferred_time']}. Does that sound right?"
        )

    def handle_user_turn_stream(self, user_text: str) -> Iterator[str]:
        newly_mentioned = self._update_lead_state(user_text)
        t_low = user_text.lower().strip()

        if t_low in ("bye", "bye!", "goodbye", "hang up", "end call"):
            msg = "Thanks for calling TenBitFlow. Have a great day!"
            self._booking_mode = False
            self._awaiting_confirm = False
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": msg})
            yield msg
            return

        if not self._booking_saved and any(
            k in t_low for k in ("update my number", "change my number", "update my contact", "change my contact")
        ):
            if not re.search(r"(?:92|0)3\d{9}|[\w\.-]+@[\w\.-]+\.\w+", user_text):
                self.lead["contact"] = None
                self._digit_buffer = ""
                self._awaiting_confirm = False
                msg = "Got it—what phone number or email should I update it to?"
                self.history.append({"role": "user", "content": user_text})
                self.history.append({"role": "assistant", "content": msg})
                yield msg
                return

        if self._booking_saved and any(
            k in t_low for k in ("email", "change my number", "update my contact", "add my email")
        ):
            msg = (
                f"I don't have an email on file yet—current contact is {self.lead['contact'] or 'none'}. "
                "Say the email address or new number you'd like me to note for the team."
            )
            self.history.append({"role": "user", "content": user_text})
            self.history.append({"role": "assistant", "content": msg})
            yield msg
            return

        booking_reply = self._deterministic_booking_reply(user_text, newly_mentioned)
        if booking_reply is not None:
            if booking_reply:
                self.history.append({"role": "user", "content": user_text})
                self.history.append({"role": "assistant", "content": booking_reply})
                yield booking_reply
            return

        broad_terms = ("all", "six", "products", "overview", "modules", "list", "every")
        is_broad = any(t in t_low for t in broad_terms)
        top_k = 5 if is_broad else 3

        context = format_voice_context(user_text, top_k=top_k)
        system_prompt = build_voice_system_prompt(context, lead=self.lead)
        prompt = _build_generate_prompt(system_prompt, self.history, user_text)

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "keep_alive": "30m",
            "options": {
                "stop": ["Caller:", "\nCaller:", "User:", "\nUser:", "\nAgent:"],
                "temperature": 0.3,
                "num_predict": 65,
            },
        }

        buffer = ""
        spoken_parts: List[str] = []

        with self._client.stream("POST", OLLAMA_GENERATE_URL, json=payload) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                token = chunk.get("response", "")
                if not token:
                    continue

                buffer += token
                parts = re.split(r"(?<=[.!?])\s+", buffer)
                if len(parts) > 1:
                    for sentence in parts[:-1]:
                        cleaned = clean_for_tts(sentence)
                        if cleaned:
                            spoken_parts.append(cleaned)
                            yield cleaned
                    buffer = parts[-1]

        if buffer.strip():
            cleaned = clean_for_tts(buffer)
            if cleaned:
                spoken_parts.append(cleaned)
                yield cleaned

        final_reply = " ".join(spoken_parts).strip()
        self.history.append({"role": "user", "content": user_text})
        self.history.append({"role": "assistant", "content": final_reply})

    def handle_user_turn(self, user_text: str) -> str:
        return " ".join(self.handle_user_turn_stream(user_text)).strip()

    def save_booking(
        self,
        name: str,
        contact: str,
        product: str,
        preferred_time: str,
        notes: str = "",
    ) -> dict:
        return book_meeting(
            name=name,
            contact=contact,
            product=product,
            preferred_time=preferred_time,
            notes=notes,
        )
