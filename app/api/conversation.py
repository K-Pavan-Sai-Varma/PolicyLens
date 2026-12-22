"""Short-lived hosted chat state. Keep message text out of the quota journal."""

from dataclasses import asdict
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID

from psycopg.types.json import Jsonb

from .state import Pending


def digest(value):
    return sha256(value.encode()).digest()


class Conversation:
    def __init__(self, connect, session: UUID, conversation: UUID, ttl):
        self.connect = connect
        self.owner = digest(f"{session}:{conversation}")
        self.ttl = ttl

    def take(self, key):
        # Consume exactly once, even across simultaneous function instances.
        with self.connect() as db:
            row = db.execute(
                "DELETE FROM policylens.pending WHERE owner=%s AND token=%s "
                "AND expires>clock_timestamp() RETURNING context",
                (self.owner, digest(key)),
            ).fetchone()
            return Pending(**row[0]) if row else None

    def save(self, message, response, pending=None):
        token = token_urlsafe(32) if pending else None
        # Retain only the recent conversation. Never feed transcript text into the model.
        turn = Jsonb(
            {
                "message": message,
                "status": response.status,
                "answer": response.answer,
                "sources": [[c.document_id, c.page] for c in response.citations],
            }
        )
        with self.connect() as db:
            db.execute("DELETE FROM policylens.turns WHERE expires<=clock_timestamp()")
            db.execute(
                "DELETE FROM policylens.pending WHERE expires<=clock_timestamp()"
            )
            db.execute(
                "INSERT INTO policylens.turns(owner,turn,expires) "
                "VALUES (%s,%s,clock_timestamp()+%s*interval '1 second')",
                (self.owner, turn, self.ttl),
            )
            db.execute(
                "DELETE FROM policylens.turns WHERE owner=%s AND id IN "
                "(SELECT id FROM policylens.turns WHERE owner=%s ORDER BY id DESC OFFSET 6)",
                (self.owner, self.owner),
            )
            db.execute("DELETE FROM policylens.pending WHERE owner=%s", (self.owner,))
            if pending:
                self._insert(db, pending, token)
        return token

    def _insert(self, db, pending, token):
        db.execute(
            "INSERT INTO policylens.pending(owner,token,context,expires) "
            "VALUES (%s,%s,%s,clock_timestamp()+%s*interval '1 second') "
            "ON CONFLICT (owner) DO NOTHING",
            (self.owner, digest(token), Jsonb(asdict(pending)), self.ttl),
        )

    def restore(self, pending, token):
        with self.connect() as db:
            self._insert(db, pending, token)
