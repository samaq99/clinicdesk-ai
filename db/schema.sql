CREATE TABLE IF NOT EXISTS patients(
    id  SERIAL PRIMARY KEY,
    full_name   TEXT NOT NULL,
    phone   TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS bookings(
    id  SERIAL PRIMARY KEY,
    slot_id TEXT NOT NULL,
    patient_id INTEGER NOT NULL REFERENCES patients(id),
    status TEXT NOT NULL DEFAULT 'booked' CHECK (status IN ('booked', 'cancelled')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking ON bookings (slot_id) WHERE status = 'booked';