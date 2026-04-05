-- ============================================================
-- Doctor's Assistant – PostgreSQL Schema
-- ============================================================

CREATE TABLE IF NOT EXISTS specialties (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS doctors (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(150) NOT NULL,
    specialty_id INTEGER NOT NULL REFERENCES specialties(id),
    phone       VARCHAR(20),
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS doctor_schedules (
    id              SERIAL PRIMARY KEY,
    doctor_id       INTEGER NOT NULL REFERENCES doctors(id),
    day_of_week     INTEGER NOT NULL CHECK (day_of_week BETWEEN 0 AND 6),
    start_time      TIME NOT NULL,
    end_time        TIME NOT NULL,
    slot_duration_min INTEGER NOT NULL DEFAULT 30,
    UNIQUE(doctor_id, day_of_week)
);

CREATE TABLE IF NOT EXISTS appointments (
    id              SERIAL PRIMARY KEY,
    doctor_id       INTEGER NOT NULL REFERENCES doctors(id),
    patient_name    VARCHAR(200) NOT NULL,
    patient_phone   VARCHAR(20),
    appointment_date DATE NOT NULL,
    start_time      TIME NOT NULL,
    end_time        TIME NOT NULL,
    status          VARCHAR(20) DEFAULT 'booked',
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE(doctor_id, appointment_date, start_time)
);

CREATE INDEX IF NOT EXISTS idx_appointments_doctor_date
    ON appointments(doctor_id, appointment_date);

-- ── Conversation history ──────────────────────────────────
CREATE TABLE IF NOT EXISTS conversation_sessions (
    id          SERIAL PRIMARY KEY,
    started_at  TIMESTAMP DEFAULT NOW(),
    ended_at    TIMESTAMP,
    summary     TEXT          -- rolling summary injected after token-trim
);

CREATE TABLE IF NOT EXISTS conversation_messages (
    id          SERIAL PRIMARY KEY,
    session_id  INTEGER NOT NULL REFERENCES conversation_sessions(id) ON DELETE CASCADE,
    role        VARCHAR(20) NOT NULL,   -- 'user' | 'assistant'
    content     TEXT NOT NULL,
    token_count INTEGER,
    created_at  TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_conv_messages_session
    ON conversation_messages(session_id, created_at);
