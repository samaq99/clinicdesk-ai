import psycopg


class PostgresPatientsRepository:
    def __init__(self, db_url: str):
        self.db_url = db_url

    def add_patient(self, full_name: str, phone: str, password_hash: str)-> int:
        try:
            with psycopg.connect(self.db_url) as conn:
                row = conn.execute("insert into patients(full_name, phone, password_hash) values(%s, %s, %s) returning id", (full_name, phone, password_hash),).fetchone()
                return row[0]
        except psycopg.errors.UniqueViolation as e:
            raise ValueError(f"Phone # {phone} is already registered") from e

    def get_by_phone(self, phone: str) -> tuple | None:
        with psycopg.connect(self.db_url) as conn:
            return conn.execute("select id, full_name, password_hash from patients where phone = %s", (phone,)).fetchone()