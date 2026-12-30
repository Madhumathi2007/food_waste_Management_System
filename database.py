
import sqlite3
from datetime import datetime

DATABASE = "food_donations.db"


# Connect to database
def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_name TEXT NOT NULL,
            quantity TEXT NOT NULL,
            food_type TEXT NOT NULL,
            donor_name TEXT NOT NULL,
            contact TEXT NOT NULL,
            location TEXT NOT NULL,
            expiry TEXT NOT NULL,
            notes TEXT,
            status TEXT DEFAULT 'Available',
            claimed_by TEXT,
            claimed_contact TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# Add new food donation
def add_donation(
    food_name,
    quantity,
    food_type,
    donor_name,
    contact,
    location,
    expiry,
    notes
):
    conn = get_connection()

    conn.execute("""
        INSERT INTO donations (
            food_name,
            quantity,
            food_type,
            donor_name,
            contact,
            location,
            expiry,
            notes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        food_name,
        quantity,
        food_type,
        donor_name,
        contact,
        location,
        expiry,
        notes
    ))

    conn.commit()
    conn.close()


# Get all donations
def get_all_donations():
    conn = get_connection()

    donations = conn.execute("""
        SELECT * FROM donations
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return donations


# Claim a food donation
def claim_donation(donation_id, organization, org_contact):

    conn = get_connection()

    current_time = datetime.now().strftime(
        "%Y-%m-%dT%H:%M"
    )

    cursor = conn.execute("""
        UPDATE donations
        SET status = 'Claimed',
            claimed_by = ?,
            claimed_contact = ?
        WHERE id = ?
        AND status = 'Available'
        AND expiry > ?
    """, (
        organization,
        org_contact,
        donation_id,
        current_time
    ))

    conn.commit()

    success = cursor.rowcount == 1

    conn.close()

    return success


# Mark donation as completed
def complete_donation(donation_id):

    conn = get_connection()

    cursor = conn.execute("""
        UPDATE donations
        SET status = 'Completed'
        WHERE id = ?
        AND status = 'Claimed'
    """, (donation_id,))

    conn.commit()

    success = cursor.rowcount == 1

    conn.close()

    return success


# Delete donation
def delete_donation(donation_id):

    conn = get_connection()

    cursor = conn.execute("""
        DELETE FROM donations
        WHERE id = ?
    """, (donation_id,))

    conn.commit()

    success = cursor.rowcount == 1

    conn.close()

    return success
