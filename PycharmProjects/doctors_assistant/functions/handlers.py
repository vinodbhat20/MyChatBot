"""
Function handlers – each one is called when the LLM invokes the
corresponding tool.  They query PostgreSQL and return JSON-serialisable dicts.
"""

import json
from datetime import datetime, timedelta, date, time as dtime
from db.connection import execute_query


# ── Helper ────────────────────────────────────────────────

def _day_of_week(d: date) -> int:
    """Return 0=Monday … 6=Sunday (matches Python's weekday())."""
    return d.weekday()


def _generate_slots(start: dtime, end: dtime, duration_min: int) -> list[dtime]:
    """Generate all possible slot start-times between start and end."""
    slots = []
    current = datetime.combine(date.today(), start)
    end_dt = datetime.combine(date.today(), end)
    delta = timedelta(minutes=duration_min)
    while current + delta <= end_dt:
        slots.append(current.time())
        current += delta
    return slots


# ── Handlers ──────────────────────────────────────────────

def get_doctors_by_specialty(specialty: str) -> str:
    """Return doctors matching a specialty (case-insensitive partial match)."""
    rows = execute_query(
        """
        SELECT d.id, d.name, s.name AS specialty
        FROM doctors d
        JOIN specialties s ON d.specialty_id = s.id
        WHERE LOWER(s.name) LIKE LOWER(%s)
        ORDER BY d.name
        """,
        (f"%{specialty}%",),
    )
    if not rows:
        return json.dumps({
            "found": False,
            "message": f"No doctors found for specialty '{specialty}' at our clinic.",
        })
    return json.dumps({
        "found": True,
        "doctors": [dict(r) for r in rows],
    })


def get_doctor_by_name(doctor_name: str) -> str:
    """Look up a doctor by name (partial, case-insensitive, ignores Dr prefix)."""
    # Strip "Dr." or "Dr" prefix so "Dr Smith" matches "John Smith"
    clean = doctor_name.strip()
    if clean.lower().startswith("dr."):
        clean = clean[3:].strip()
    elif clean.lower().startswith("dr "):
        clean = clean[3:].strip()

    rows = execute_query(
        """
        SELECT d.id, d.name, s.name AS specialty
        FROM doctors d
        JOIN specialties s ON d.specialty_id = s.id
        WHERE LOWER(d.name) LIKE LOWER(%s)
        """,
        (f"%{clean}%",),
    )
    if not rows:
        return json.dumps({
            "found": False,
            "message": f"No doctor named '{doctor_name}' found at our clinic.",
        })
    return json.dumps({
        "found": True,
        "doctors": [dict(r) for r in rows],
    })


def check_availability(doctor_id: int, date: str, time: str) -> str:
    """Check if a doctor is available at a specific date/time."""
    target_date = datetime.strptime(date, "%Y-%m-%d").date()
    target_time = datetime.strptime(time, "%H:%M").time()
    dow = _day_of_week(target_date)

    # 1. Check if doctor works on that day
    schedule = execute_query(
        """
        SELECT start_time, end_time, slot_duration_min
        FROM doctor_schedules
        WHERE doctor_id = %s AND day_of_week = %s
        """,
        (doctor_id, dow),
    )
    if not schedule:
        return json.dumps({
            "available": False,
            "reason": "Doctor does not work on this day.",
        })

    sched = schedule[0]
    start = sched["start_time"]
    end = sched["end_time"]
    duration = sched["slot_duration_min"]

    # 2. Check if time falls within working hours
    valid_slots = _generate_slots(start, end, duration)
    if target_time not in valid_slots:
        return json.dumps({
            "available": False,
            "reason": f"Requested time is outside working hours ({start.strftime('%H:%M')}-{end.strftime('%H:%M')}) or not on a valid slot boundary.",
        })

    # 3. Check if slot is already booked
    booked = execute_query(
        """
        SELECT id FROM appointments
        WHERE doctor_id = %s
          AND appointment_date = %s
          AND start_time = %s
          AND status = 'booked'
        """,
        (doctor_id, target_date, target_time),
    )
    if booked:
        return json.dumps({
            "available": False,
            "reason": "This slot is already booked.",
        })

    slot_end = (datetime.combine(target_date, target_time) + timedelta(minutes=duration)).time()
    return json.dumps({
        "available": True,
        "doctor_id": doctor_id,
        "date": date,
        "start_time": time,
        "end_time": slot_end.strftime("%H:%M"),
    })


def get_next_available_slot(doctor_id: int, date: str) -> str:
    """Find the next free slot for a doctor, searching up to 7 days ahead."""
    start_date = datetime.strptime(date, "%Y-%m-%d").date()

    for day_offset in range(7):
        check_date = start_date + timedelta(days=day_offset)
        dow = _day_of_week(check_date)

        schedule = execute_query(
            """
            SELECT start_time, end_time, slot_duration_min
            FROM doctor_schedules
            WHERE doctor_id = %s AND day_of_week = %s
            """,
            (doctor_id, dow),
        )
        if not schedule:
            continue

        sched = schedule[0]
        all_slots = _generate_slots(sched["start_time"], sched["end_time"], sched["slot_duration_min"])

        # Get already-booked slots for this date
        booked_rows = execute_query(
            """
            SELECT start_time FROM appointments
            WHERE doctor_id = %s AND appointment_date = %s AND status = 'booked'
            """,
            (doctor_id, check_date),
        )
        booked_times = {r["start_time"] for r in booked_rows}

        # Skip past slots if checking today
        now = datetime.now()
        for slot in all_slots:
            if check_date == now.date() and slot <= now.time():
                continue
            if slot not in booked_times:
                slot_end = (datetime.combine(check_date, slot) + timedelta(minutes=sched["slot_duration_min"])).time()
                return json.dumps({
                    "found": True,
                    "doctor_id": doctor_id,
                    "date": check_date.strftime("%Y-%m-%d"),
                    "day": check_date.strftime("%A"),
                    "start_time": slot.strftime("%H:%M"),
                    "end_time": slot_end.strftime("%H:%M"),
                })

    return json.dumps({
        "found": False,
        "message": "No available slots found in the next 7 days.",
    })


def book_appointment(
    doctor_id: int,
    date: str,
    time: str,
    patient_name: str,
    patient_phone: str,
) -> str:
    """Book an appointment and mark the slot as taken."""
    target_date = datetime.strptime(date, "%Y-%m-%d").date()
    target_time = datetime.strptime(time, "%H:%M").time()

    # Get slot duration
    schedule = execute_query(
        """
        SELECT slot_duration_min FROM doctor_schedules
        WHERE doctor_id = %s AND day_of_week = %s
        """,
        (doctor_id, _day_of_week(target_date)),
    )
    if not schedule:
        return json.dumps({"success": False, "message": "Doctor not available on this day."})

    duration = schedule[0]["slot_duration_min"]
    end_time = (datetime.combine(target_date, target_time) + timedelta(minutes=duration)).time()

    try:
        execute_query(
            """
            INSERT INTO appointments (doctor_id, patient_name, patient_phone,
                                      appointment_date, start_time, end_time)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (doctor_id, patient_name, patient_phone, target_date, target_time, end_time),
            fetch=False,
        )
        # Get doctor name for confirmation
        doc = execute_query("SELECT name FROM doctors WHERE id = %s", (doctor_id,))
        doctor_name = doc[0]["name"] if doc else "the doctor"

        return json.dumps({
            "success": True,
            "appointment": {
                "doctor": doctor_name,
                "patient": patient_name,
                "date": date,
                "day": target_date.strftime("%A"),
                "start_time": target_time.strftime("%H:%M"),
                "end_time": end_time.strftime("%H:%M"),
            },
        })
    except Exception as e:
        return json.dumps({"success": False, "message": str(e)})


# ── Dispatcher ────────────────────────────────────────────

FUNCTION_MAP = {
    "get_doctors_by_specialty": get_doctors_by_specialty,
    "get_doctor_by_name": get_doctor_by_name,
    "check_availability": check_availability,
    "get_next_available_slot": get_next_available_slot,
    "book_appointment": book_appointment,
}


def dispatch(function_name: str, arguments: dict) -> str:
    """Look up and call the right handler; return its JSON string result."""
    handler = FUNCTION_MAP.get(function_name)
    if not handler:
        return json.dumps({"error": f"Unknown function: {function_name}"})
    return handler(**arguments)
