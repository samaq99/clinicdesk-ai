CREATE TABLE IF NOT EXISTS bookings(
    id  SERIAL PRIMARY KEY,
    slot_id TEXT NOT NULL UNIQUE,
    patient_id TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS patients(
    id  SERIAL PRIMARY KEY,
    full_name   TEXT NOT NULL,
    phone   TEXT NOT NULL UNIQUE,
    password_hash   TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);