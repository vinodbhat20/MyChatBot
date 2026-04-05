"""
OpenAI Function Calling tool definitions.

Each tool maps to a handler in handlers.py.
The LLM reads these schemas to decide WHEN and HOW to call each function.
"""

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_doctors_by_specialty",
            "description": (
                "Retrieve all doctors who belong to a given medical specialty. "
                "Use this when the caller describes symptoms and you have identified "
                "the likely specialty, or when the caller directly asks for a specialty."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "specialty": {
                        "type": "string",
                        "description": (
                            "The medical specialty name, e.g. 'Orthopedics', "
                            "'Dermatology', 'General Medicine', 'Cardiology', etc."
                        ),
                    }
                },
                "required": ["specialty"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_doctor_by_name",
            "description": (
                "Look up a specific doctor by name. Use when the caller asks "
                "for a doctor by name (e.g. 'I want to see Dr. Rajesh Kumar')."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_name": {
                        "type": "string",
                        "description": "Full or partial name of the doctor.",
                    }
                },
                "required": ["doctor_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": (
                "Check whether a specific doctor is available on a given date and time. "
                "Returns whether the slot is free or not."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {
                        "type": "integer",
                        "description": "The doctor's database ID.",
                    },
                    "date": {
                        "type": "string",
                        "description": "Date in YYYY-MM-DD format.",
                    },
                    "time": {
                        "type": "string",
                        "description": "Time in HH:MM (24-hour) format.",
                    },
                },
                "required": ["doctor_id", "date", "time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_next_available_slot",
            "description": (
                "Find the next available appointment slot for a doctor on or after "
                "a given date. Use this when the requested slot is unavailable to "
                "suggest an alternative."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {
                        "type": "integer",
                        "description": "The doctor's database ID.",
                    },
                    "date": {
                        "type": "string",
                        "description": "Starting date in YYYY-MM-DD format.",
                    },
                },
                "required": ["doctor_id", "date"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_appointment",
            "description": (
                "Book an appointment for a patient with a doctor at a specific "
                "date and time. Call this only after the caller has confirmed the slot."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "doctor_id": {
                        "type": "integer",
                        "description": "The doctor's database ID.",
                    },
                    "date": {
                        "type": "string",
                        "description": "Appointment date in YYYY-MM-DD format.",
                    },
                    "time": {
                        "type": "string",
                        "description": "Appointment time in HH:MM (24-hour) format.",
                    },
                    "patient_name": {
                        "type": "string",
                        "description": "Full name of the patient.",
                    },
                    "patient_phone": {
                        "type": "string",
                        "description": "Patient's phone number.",
                    },
                },
                "required": ["doctor_id", "date", "time", "patient_name", "patient_phone"],
            },
        },
    },
]
