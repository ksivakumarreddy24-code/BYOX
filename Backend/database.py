
import os
import importlib
import secrets
import hashlib
from pathlib import Path
from datetime import timedelta

psycopg = importlib.import_module("psycopg")

try:
    dotenv = importlib.import_module("dotenv")
    dotenv.load_dotenv(Path(__file__).with_name(".env"))
except ModuleNotFoundError:
    pass


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=5
    )


def check_database():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                return cursor.fetchone()[0] == 1
    except psycopg.Error:
        return False


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


def register_device(
    organisation_id, user_id, device_name,
    device_type, public_key
):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO devices (
                    organisation_id, user_id, device_name,
                    device_type, public_key, status
                )
                SELECT %s, id, %s, %s, %s, 'pending'
                FROM users
                WHERE organisation_id = %s
                AND id = %s
                AND is_active = TRUE
                RETURNING id, status, registered_at
            """, (
                organisation_id, device_name, device_type,
                public_key, organisation_id, user_id
            ))

            return cursor.fetchone()


def create_session(organisation_id, user_id, device_id):
    session_token = secrets.token_urlsafe(32)
    token_hash = hash_token(session_token)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO sessions (
                    organisation_id, user_id, device_id,
                    token_hash, status, created_at,
                    last_activity, expires_at
                )
                SELECT %s, u.id, d.id, %s, 'active',
                       CURRENT_TIMESTAMP, CURRENT_TIMESTAMP,
                       CURRENT_TIMESTAMP + INTERVAL '8 hours'
                FROM users u
                JOIN devices d
                  ON d.user_id = u.id
                 AND d.organisation_id = u.organisation_id
                WHERE u.organisation_id = %s
                  AND u.id = %s
                  AND d.id = %s
                  AND u.is_active = TRUE
                  AND d.status = 'active'
                RETURNING id, expires_at
            """, (
                organisation_id, token_hash,
                organisation_id, user_id, device_id
            ))

            result = cursor.fetchone()

            if result is None:
                return None

            return {
                "session_id": str(result[0]),
                "session_token": session_token,
                "expires_at": result[1]
            }


def create_challenge(session_id, session_token):
    from security import hash_nonce

    token_hash = hash_token(session_token)
    nonce = secrets.token_urlsafe(32)
    nonce_hash = hash_nonce(nonce)

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT s.organisation_id, s.device_id
                FROM sessions s
                JOIN devices d
                  ON d.id = s.device_id
                 AND d.organisation_id = s.organisation_id
                WHERE s.id = %s
                  AND s.token_hash = %s
                  AND s.status = 'active'
                  AND s.expires_at > CURRENT_TIMESTAMP
                  AND d.status = 'active'
            """, (session_id, token_hash))

            session = cursor.fetchone()

            if session is None:
                return None

            organisation_id, device_id = session

            cursor.execute("""
                INSERT INTO challenges (
                    organisation_id, session_id, device_id,
                    nonce_hash, created_at, expires_at
                )
                VALUES (
                    %s, %s, %s, %s,
                    CURRENT_TIMESTAMP,
                    CURRENT_TIMESTAMP + INTERVAL '60 seconds'
                )
                RETURNING expires_at
            """, (
                organisation_id, session_id,
                device_id, nonce_hash
            ))

            expires_at = cursor.fetchone()[0]

            return {
                "nonce": nonce,
                "expires_at": expires_at
            }


def verify_device_challenge(
    session_id, session_token, nonce, signature
):
    from security import hash_nonce, verify_challenge

    token_hash = hash_token(session_token)
    nonce_hash = hash_nonce(nonce)

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT c.organisation_id, c.device_id,
                       d.public_key
                FROM challenges c
                JOIN sessions s
                  ON s.id = c.session_id
                 AND s.organisation_id = c.organisation_id
                 AND s.device_id = c.device_id
                JOIN devices d
                  ON d.id = c.device_id
                 AND d.organisation_id = c.organisation_id
                WHERE c.session_id = %s
                  AND c.nonce_hash = %s
                  AND c.used_at IS NULL
                  AND c.expires_at > CURRENT_TIMESTAMP
                  AND s.token_hash = %s
                  AND s.status = 'active'
                  AND s.expires_at > CURRENT_TIMESTAMP
                  AND d.status = 'active'
            """, (session_id, nonce_hash, token_hash))

            challenge = cursor.fetchone()

            if challenge is None:
                return False

            organisation_id, device_id, public_key = challenge

            if not verify_challenge(public_key, nonce, signature):
                return False

            # Consume the challenge exactly once.
            cursor.execute("""
                UPDATE challenges
                SET used_at = CURRENT_TIMESTAMP
                WHERE organisation_id = %s
                  AND session_id = %s
                  AND device_id = %s
                  AND nonce_hash = %s
                  AND used_at IS NULL
                  AND expires_at > CURRENT_TIMESTAMP
                RETURNING id
            """, (
                organisation_id, session_id,
                device_id, nonce_hash
            ))

            consumed = cursor.fetchone()

            if consumed is None:
                return False

            cursor.execute("""
                UPDATE sessions
                SET last_activity = CURRENT_TIMESTAMP
                WHERE id = %s
                  AND organisation_id = %s
            """, (session_id, organisation_id))

            return True
