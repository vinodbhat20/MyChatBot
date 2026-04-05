"""
ChatManager – manages conversation state and OpenAI API calls.

Memory management added:
  • Token counting via tiktoken (utils/token_utils.py)
  • Automatic summarisation + trim when token budget is exceeded
  • Full conversation history persisted to PostgreSQL via db/history_manager.py

Flow per user message:
  1. Append user message to history; persist to DB
  2. If token budget exceeded → summarise old messages, trim, update DB
  3. Send history + tools to OpenAI Chat Completion
  4. If response contains tool_calls → execute each, feed results back, repeat
  5. When response is a plain assistant message → persist + return it
"""

import json
from datetime import datetime
from openai import OpenAI

from config import OPENAI_API_KEY, OPENAI_MODEL, SYSTEM_PROMPT
from config import MAX_CONTEXT_TOKENS, SUMMARY_KEEP_MESSAGES
from functions.definitions import TOOL_DEFINITIONS
from functions.handlers import dispatch
from db.history_manager import (
    create_session,
    close_session,
    save_message,
    update_session_summary,
)
from utils.token_utils import count_messages_tokens, count_text_tokens

_SUMMARY_SYSTEM = (
    "You are a medical clinic assistant. Summarise the conversation below "
    "concisely but completely. Preserve: patient name and phone, doctor name "
    "and specialty, any appointment date/time booked or discussed, and any "
    "symptoms or preferences mentioned."
)


class ChatManager:
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT},
        ]
        self.session_id: int = create_session()
        print(f"  [Session] Started session #{self.session_id}")

    # ── helpers ───────────────────────────────────────────────────────────

    def _today_context(self) -> str:
        now = datetime.now()
        return (
            f"[Current date: {now.strftime('%A, %B %d, %Y')} | "
            f"Current time: {now.strftime('%I:%M %p')}]"
        )

    def _token_count(self) -> int:
        return count_messages_tokens(self.messages)

    # ── memory management ─────────────────────────────────────────────────

    def _summarise_messages(self, messages: list[dict]) -> str:
        """Call the LLM to produce a prose summary of the given messages."""
        conversation_text = "\n".join(
            f"{m['role'].upper()}: {m.get('content') or ''}"
            for m in messages
            if m.get("content")
        )
        response = self.client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": _SUMMARY_SYSTEM},
                {"role": "user", "content": conversation_text},
            ],
        )
        return response.choices[0].message.content or ""

    def _trim_and_summarise(self) -> None:
        """
        Summarise old messages and replace them with a single context block,
        keeping the last SUMMARY_KEEP_MESSAGES messages verbatim.
        Updates the session summary in the database.
        """
        system_msg = self.messages[0]
        non_system = self.messages[1:]

        if len(non_system) <= SUMMARY_KEEP_MESSAGES:
            return  # nothing old enough to trim

        old_msgs = non_system[:-SUMMARY_KEEP_MESSAGES]
        recent_msgs = non_system[-SUMMARY_KEEP_MESSAGES:]

        print(
            f"  [Memory] Token budget exceeded "
            f"({self._token_count()} > {MAX_CONTEXT_TOKENS}). "
            f"Summarising {len(old_msgs)} messages…"
        )

        summary = self._summarise_messages(old_msgs)

        # Persist summary to DB
        update_session_summary(self.session_id, summary)

        # Replace old messages with a single summary block
        self.messages = [
            system_msg,
            {
                "role": "assistant",
                "content": f"[Earlier conversation summary]\n{summary}",
            },
            *recent_msgs,
        ]
        print(
            f"  [Memory] Trimmed to {self._token_count()} tokens after summarisation."
        )

    # ── main interface ────────────────────────────────────────────────────

    def send_message(self, user_input: str) -> str:
        """Process a user message and return the assistant's reply."""
        full_content = f"{self._today_context()}\n{user_input}"
        self.messages.append({"role": "user", "content": full_content})

        # Persist user message (store clean input without injected context)
        save_message(
            self.session_id,
            "user",
            user_input,
            count_text_tokens(user_input),
        )

        # Trim if over budget
        if self._token_count() > MAX_CONTEXT_TOKENS:
            self._trim_and_summarise()

        while True:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=self.messages,
                tools=TOOL_DEFINITIONS,
                tool_choice="auto",
            )

            choice = response.choices[0]
            message = choice.message

            if message.tool_calls:
                self.messages.append(message.model_dump())

                for tool_call in message.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments)

                    print(f"  [Function call] {fn_name}({fn_args})")

                    result = dispatch(fn_name, fn_args)

                    print(f"  [Function result] {result[:200]}…")

                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    })

                continue

            assistant_reply = message.content or ""
            self.messages.append({"role": "assistant", "content": assistant_reply})

            # Persist assistant message
            save_message(
                self.session_id,
                "assistant",
                assistant_reply,
                count_text_tokens(assistant_reply),
            )

            return assistant_reply

    def end_session(self) -> None:
        """Mark the session as closed in the database."""
        close_session(self.session_id)
        print(f"  [Session] Closed session #{self.session_id}")