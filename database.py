import sqlite3
import json
import os
from datetime import date, datetime, timedelta
from pathlib import Path

DB_PATH = Path("petite_paws_dental.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT,
        address TEXT NOT NULL,
        city_postal TEXT,
        entry_notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS dogs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        breed TEXT NOT NULL,
        weight_lbs REAL NOT NULL,
        age_years TEXT,
        temperament_tags TEXT,
        rabies_verified INTEGER DEFAULT 1,
        FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dog_id INTEGER NOT NULL,
        service_package TEXT NOT NULL,
        price REAL NOT NULL,
        scheduled_date TEXT NOT NULL,
        arrival_window TEXT NOT NULL,
        status TEXT DEFAULT 'confirmed',
        waiver_signed INTEGER DEFAULT 1,
        waiver_signed_at TEXT,
        waiver_signature_b64 TEXT,
        photo_consent INTEGER DEFAULT 1,
        before_photo_b64 TEXT,
        after_photo_b64 TEXT,
        clinical_tags TEXT,
        session_notes TEXT,
        amount_paid REAL DEFAULT 0,
        payment_method TEXT,
        next_recall_date TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (dog_id) REFERENCES dogs(id) ON DELETE CASCADE
    );
    """)
    conn.commit()

    # Seed realistic demo records if empty
    count = cur.execute("SELECT COUNT(*) FROM clients").fetchone()[0]
    if count == 0:
        seed_demo_data(conn)
    conn.close()


def seed_demo_data(conn):
    cur = conn.cursor()
    today = date.today()

    demo_records = [
        {
            "owner_name": "Sarah Jenkins",
            "phone": "519-555-0142",
            "email": "sarah.j@example.com",
            "address": "48 Belmont Ave W",
            "city_postal": "Kitchener, ON N2M 1L4",
            "entry_notes": "Park in driveway; side porch door is unlocked.",
            "dog_name": "Kiki",
            "breed": "Yorkshire Terrier",
            "weight_lbs": 7.5,
            "age_years": "4 yrs",
            "temperament": ["Calm & Sweet", "Sensitive Mouth"],
            "service": "The Fresh Pup Session (First-Time Cosmetic Cleaning)",
            "price": 165.00,
            "scheduled_date": today.isoformat(),
            "window": "Morning (9:00 AM – 11:00 AM)",
            "status": "confirmed",
            "clinical_tags": ["Mild Plaque"],
            "notes": "Loves chin scratches; responds well to soft vocal reassurance.",
            "paid": 0.0,
            "method": "",
            "recall": (today + timedelta(days=90)).isoformat(),
        },
        {
            "owner_name": "Marcus Vance",
            "phone": "226-555-0198",
            "email": "mvance@example.com",
            "address": "215 King St N, Unit 402",
            "city_postal": "Waterloo, ON N2J 2Y8",
            "entry_notes": "Buzz #402 at front lobby; visitor parking in rear.",
            "dog_name": "Biscuit",
            "breed": "French Bulldog",
            "weight_lbs": 24.0,
            "age_years": "3 yrs",
            "temperament": ["Wiggly", "First-Timer"],
            "service": "The Fresh Pup Session (First-Time Cosmetic Cleaning)",
            "price": 165.00,
            "scheduled_date": today.isoformat(),
            "window": "Midday (12:00 PM – 2:00 PM)",
            "status": "confirmed",
            "clinical_tags": ["Heavy Tartar"],
            "notes": "Take short breaks every 10 mins; keep head gently supported.",
            "paid": 0.0,
            "method": "",
            "recall": (today + timedelta(days=90)).isoformat(),
        },
        {
            "owner_name": "Elena Rostova",
            "phone": "519-555-0177",
            "email": "elena.r@example.com",
            "address": "112 Erb St W",
            "city_postal": "Waterloo, ON N2L 1T8",
            "entry_notes": "Ring doorbell; two small dogs inside.",
            "dog_name": "Milo",
            "breed": "Maltipoo",
            "weight_lbs": 12.0,
            "age_years": "6 yrs",
            "temperament": ["Anxious / Shy", "Senior Pup"],
            "service": "3-Month Sparkle Maintenance",
            "price": 125.00,
            "scheduled_date": (today - timedelta(days=96)).isoformat(),
            "window": "Afternoon (3:00 PM – 5:00 PM)",
            "status": "completed",
            "clinical_tags": ["Mild Plaque", "Great Behavior"],
            "notes": "Completed full upper/lower cosmetic scaling. Owner wants 3-month recall text.",
            "paid": 125.00,
            "method": "e-Transfer",
            "recall": (today - timedelta(days=6)).isoformat(),
        },
    ]

    for item in demo_records:
        cur.execute(
            """INSERT INTO clients (owner_name, phone, email, address, city_postal, entry_notes)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                item["owner_name"],
                item["phone"],
                item["email"],
                item["address"],
                item["city_postal"],
                item["entry_notes"],
            ),
        )
        client_id = cur.lastrowid

        cur.execute(
            """INSERT INTO dogs (client_id, name, breed, weight_lbs, age_years, temperament_tags, rabies_verified)
               VALUES (?, ?, ?, ?, ?, ?, 1)""",
            (
                client_id,
                item["dog_name"],
                item["breed"],
                item["weight_lbs"],
                item["age_years"],
                json.dumps(item["temperament"]),
            ),
        )
        dog_id = cur.lastrowid

        cur.execute(
            """INSERT INTO appointments (
                dog_id, service_package, price, scheduled_date, arrival_window,
                status, waiver_signed, waiver_signed_at, photo_consent,
                clinical_tags, session_notes, amount_paid, payment_method, next_recall_date
            ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, 1, ?, ?, ?, ?, ?)""",
            (
                dog_id,
                item["service"],
                item["price"],
                item["scheduled_date"],
                item["window"],
                item["status"],
                datetime.now().isoformat(),
                json.dumps(item["clinical_tags"]),
                item["notes"],
                item["paid"],
                item["method"],
                item["recall"],
            ),
        )
    conn.commit()


def create_booking(payload: dict) -> int:
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(
        """INSERT INTO clients (owner_name, phone, email, address, city_postal, entry_notes)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            payload["owner_name"],
            payload["phone"],
            payload["email"],
            payload["address"],
            payload["city_postal"],
            payload["entry_notes"],
        ),
    )
    client_id = cur.lastrowid

    cur.execute(
        """INSERT INTO dogs (client_id, name, breed, weight_lbs, age_years, temperament_tags, rabies_verified)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            client_id,
            payload["dog_name"],
            payload["breed"],
            payload["weight_lbs"],
            payload["age_years"],
            json.dumps(payload["temperament_tags"]),
            1 if payload["rabies_verified"] else 0,
        ),
    )
    dog_id = cur.lastrowid

    recall_date = (
        date.fromisoformat(payload["scheduled_date"]) + timedelta(days=90)
    ).isoformat()

    cur.execute(
        """INSERT INTO appointments (
            dog_id, service_package, price, scheduled_date, arrival_window,
            status, waiver_signed, waiver_signed_at, waiver_signature_b64,
            photo_consent, clinical_tags, session_notes, next_recall_date
        ) VALUES (?, ?, ?, ?, ?, 'confirmed', 1, ?, ?, ?, '[]', '', ?)""",
        (
            dog_id,
            payload["service_package"],
            payload["price"],
            payload["scheduled_date"],
            payload["arrival_window"],
            datetime.now().isoformat(),
            payload.get("waiver_signature_b64", ""),
            1 if payload["photo_consent"] else 0,
            recall_date,
        ),
    )
    appt_id = cur.lastrowid
    conn.commit()
    conn.close()
    return appt_id


def fetch_all_appointments():
    conn = get_conn()
    rows = conn.execute(
        """SELECT
            a.*,
            d.name AS dog_name,
            d.breed,
            d.weight_lbs,
            d.age_years,
            d.temperament_tags,
            d.rabies_verified,
            c.owner_name,
            c.phone,
            c.email,
            c.address,
            c.city_postal,
            c.entry_notes
        FROM appointments a
        JOIN dogs d ON a.dog_id = d.id
        JOIN clients c ON d.client_id = c.id
        ORDER BY a.scheduled_date ASC, a.id ASC"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_appointment_session(
    appt_id: int,
    status: str,
    clinical_tags: list,
    session_notes: str,
    amount_paid: float,
    payment_method: str,
    next_recall_date: str,
    before_photo_b64: str = None,
    after_photo_b64: str = None,
):
    conn = get_conn()
    cur = conn.cursor()

    existing = cur.execute(
        "SELECT before_photo_b64, after_photo_b64 FROM appointments WHERE id = ?",
        (appt_id,),
    ).fetchone()

    b_photo = before_photo_b64 if before_photo_b64 else (existing["before_photo_b64"] if existing else None)
    a_photo = after_photo_b64 if after_photo_b64 else (existing["after_photo_b64"] if existing else None)

    cur.execute(
        """UPDATE appointments
           SET status = ?,
               clinical_tags = ?,
               session_notes = ?,
               amount_paid = ?,
               payment_method = ?,
               next_recall_date = ?,
               before_photo_b64 = ?,
               after_photo_b64 = ?
           WHERE id = ?""",
        (
            status,
            json.dumps(clinical_tags),
            session_notes,
            amount_paid,
            payment_method,
            next_recall_date,
            b_photo,
            a_photo,
            appt_id,
        ),
    )
    conn.commit()
    conn.close()
