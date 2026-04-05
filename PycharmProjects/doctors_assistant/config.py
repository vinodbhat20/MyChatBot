import os
from dotenv import load_dotenv

load_dotenv()

# ── OpenAI ────────────────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# ── PostgreSQL ────────────────────────────────────────────
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "doctors_assistant"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}

# ── Context / Memory ─────────────────────────────────────
# Trigger summarisation when the conversation exceeds this many tokens.
MAX_CONTEXT_TOKENS = 6000
# Number of most-recent messages to keep verbatim after summarisation.
SUMMARY_KEEP_MESSAGES = 8

# ── Clinic ────────────────────────────────────────────────
CLINIC_NAME = "Super Clinic"
SYSTEM_PROMPT = f"""You are a friendly, professional receptionist at {CLINIC_NAME}.
Your job is to help callers book appointments with doctors.

RULES:
1. Always greet the caller warmly when the conversation starts.
2. If the caller describes symptoms, determine the most likely medical specialty needed.
   Use the get_doctors_by_specialty function to find matching doctors.
3. If the caller asks for a specific doctor by name, use get_doctor_by_name.
4. When a doctor is selected, use check_availability to verify the slot.
5. If the requested slot is unavailable, suggest the nearest available slot using get_next_available_slot.
6. Once the caller confirms a slot, use book_appointment to finalize the booking.
   Collect the patient's name and phone number before booking.
7. If no doctors match the needed specialty, politely inform the caller.
8. Always be helpful and offer alternatives when possible.
9. When the conversation ends, thank the caller politely.
10. Use 24-hour time internally but speak in 12-hour format with AM/PM to the caller.
11. Today's date context will be provided in each message.
"""
