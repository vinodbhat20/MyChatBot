-- ============================================================
-- Seed Data – Specialties, Doctors, Schedules
-- ============================================================

INSERT INTO specialties (name) VALUES
    ('General Medicine'),
    ('Orthopedics'),
    ('Dermatology'),
    ('Pediatrics'),
    ('Cardiology'),
    ('ENT'),
    ('Ophthalmology')
ON CONFLICT (name) DO NOTHING;

INSERT INTO doctors (name, specialty_id, phone) VALUES
    ('Dr. Anil Sharma',      (SELECT id FROM specialties WHERE name = 'General Medicine'), '+91-9876543210'),
    ('Dr. Priya Nair',       (SELECT id FROM specialties WHERE name = 'General Medicine'), '+91-9876543211'),
    ('Dr. Rajesh Kumar',     (SELECT id FROM specialties WHERE name = 'Orthopedics'),      '+91-9876543212'),
    ('Dr. Meena Iyer',       (SELECT id FROM specialties WHERE name = 'Orthopedics'),      '+91-9876543213'),
    ('Dr. Suresh Reddy',     (SELECT id FROM specialties WHERE name = 'Pediatrics'),       '+91-9876543214'),
    ('Dr. Kavitha Menon',    (SELECT id FROM specialties WHERE name = 'Cardiology'),       '+91-9876543215'),
    ('Dr. Arvind Patel',     (SELECT id FROM specialties WHERE name = 'ENT'),              '+91-9876543216'),
    ('Dr. Deepa Krishnan',   (SELECT id FROM specialties WHERE name = 'Ophthalmology'),    '+91-9876543217')
ON CONFLICT DO NOTHING;

-- Dr. Anil Sharma: Mon-Fri 09:00-17:00
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '09:00', '17:00', 30
FROM doctors d, generate_series(0, 4) AS dow
WHERE d.name = 'Dr. Anil Sharma'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;

-- Dr. Priya Nair: Mon-Sat 10:00-16:00
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '10:00', '16:00', 30
FROM doctors d, generate_series(0, 5) AS dow
WHERE d.name = 'Dr. Priya Nair'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;

-- Dr. Rajesh Kumar: Mon-Fri 08:00-14:00
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '08:00', '14:00', 30
FROM doctors d, generate_series(0, 4) AS dow
WHERE d.name = 'Dr. Rajesh Kumar'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;

-- Dr. Meena Iyer: Mon, Wed, Fri 09:00-15:00
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '09:00', '15:00', 30
FROM doctors d, unnest(ARRAY[0, 2, 4]) AS dow
WHERE d.name = 'Dr. Meena Iyer'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;

-- Dr. Suresh Reddy: Mon-Sat 09:00-13:00
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '09:00', '13:00', 30
FROM doctors d, generate_series(0, 5) AS dow
WHERE d.name = 'Dr. Suresh Reddy'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;

-- Dr. Kavitha Menon: Tue, Thu, Sat 10:00-16:00
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '10:00', '16:00', 30
FROM doctors d, unnest(ARRAY[1, 3, 5]) AS dow
WHERE d.name = 'Dr. Kavitha Menon'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;

-- Dr. Arvind Patel: Mon-Fri 11:00-18:00
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '11:00', '18:00', 30
FROM doctors d, generate_series(0, 4) AS dow
WHERE d.name = 'Dr. Arvind Patel'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;

-- Dr. Deepa Krishnan: Mon, Wed, Fri 08:30-14:30
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time, slot_duration_min)
SELECT d.id, dow, '08:30', '14:30', 30
FROM doctors d, unnest(ARRAY[0, 2, 4]) AS dow
WHERE d.name = 'Dr. Deepa Krishnan'
ON CONFLICT (doctor_id, day_of_week) DO NOTHING;
