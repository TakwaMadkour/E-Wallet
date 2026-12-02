
class TransactionIntentRepository:

    def create(
        self,
        conn,
        idempotency_key,
        user_id,
        wallet_id,
        counterparty_wallet_id,
        operation,
        amount_minor
    ):
        cur = conn.execute(
            """
            INSERT INTO transaction_intents(
                idempotency_key,
                user_id,
                wallet_id,
                counterparty_wallet_id,
                operation,
                amount_minor,
                state
            )
            VALUES (?, ?, ?, ?, ?, ?, 'pending')
            """,
            (
                idempotency_key,
                user_id,
                wallet_id,
                counterparty_wallet_id,
                operation,
                int(amount_minor)
            )
        )

        return cur.lastrowid

    def get(self, conn, intent_id):
        return conn.execute(
            """
            SELECT *
            FROM transaction_intents
            WHERE intent_id=?
            """,
            (intent_id,)
        ).fetchone()

    def update_state(self, conn, intent_id, new_state):
        return conn.execute(
            """
            UPDATE transaction_intents
            SET state=?,
                updated_at=CURRENT_TIMESTAMP
            WHERE intent_id=?
            """,
            (new_state, intent_id)
        ).rowcount

    def add_event(
        self,
        conn,
        intent_id,
        old_state,
        new_state,
        actor_user_id,
        reason=None
    ):
        conn.execute(
            """
            INSERT INTO transaction_intent_events(
                intent_id,
                old_state,
                new_state,
                actor_user_id,
                reason
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                intent_id,
                old_state,
                new_state,
                actor_user_id,
                reason
            )
        )

    def get_owner(self, conn, intent_id):
        return conn.execute(
            """
            SELECT user_id
            FROM transaction_intents
            WHERE intent_id=?
            """,
            (intent_id,)
        ).fetchone()

    def list_all(self, conn, limit=200):
        return conn.execute(
            """
            SELECT *
            FROM transaction_intents
            ORDER BY intent_id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
