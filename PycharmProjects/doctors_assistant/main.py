#!/usr/bin/env python3
"""
Doctor's Assistant – CLI Chatbot
Run:  python main.py
"""

import sys
from config import CLINIC_NAME, OPENAI_API_KEY
from utils.chat_manager import ChatManager


BANNER = f"""
╔══════════════════════════════════════════════════╗
║       🏥  {CLINIC_NAME} - Doctor's Assistant           ║
║                                                  ║
║  Book appointments, check doctor availability,   ║
║  and get help finding the right specialist.       ║
║                                                  ║
║  Type 'quit' or 'exit' to end the conversation.  ║
╚══════════════════════════════════════════════════╝
"""


def main():
    if not OPENAI_API_KEY:
        print("❌ ERROR: OPENAI_API_KEY is not set.")
        print("Set it with:  export OPENAI_API_KEY='sk-...'")
        sys.exit(1)

    print(BANNER)

    chat = ChatManager()

    greeting = chat.send_message("(Caller has connected to the clinic reception.)")
    print(f"\n🤖 Agent: {greeting}\n")

    try:
        while True:
            try:
                user_input = input("👤 You: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\nGoodbye!")
                break

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit", "bye", "q"):
                farewell = chat.send_message("I'd like to end the call. Goodbye!")
                print(f"\n🤖 Agent: {farewell}\n")
                break

            reply = chat.send_message(user_input)
            print(f"\n🤖 Agent: {reply}\n")
    finally:
        chat.end_session()


if __name__ == "__main__":
    main()
