
class PolicyRepository:

    def get(self, conn, key):
        return conn.execute(
            """
            SELECT policy_value
            FROM transaction_policies
            WHERE policy_key=?
            """,
            (key,)
        ).fetchone()

    def set(self, conn, key, value):
        conn.execute(
            """
            INSERT INTO transaction_policies(
                policy_key,
                policy_value,
                updated_at
            )
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(policy_key)
            DO UPDATE SET
                policy_value=excluded.policy_value,
                updated_at=CURRENT_TIMESTAMP
            """,
            (key, int(value))
        )

    def daily_spending(self, conn, wallet_id, kind):
        row = conn.execute(
            """
            SELECT COALESCE(SUM(t.amount_minor), 0) AS spent
            FROM transactions t
            WHERE t.transaction_type=?
            AND date(t.created_at)=date('now')
            AND EXISTS (
                SELECT 1
                FROM ledger_entries le
                WHERE le.transaction_id=t.transaction_id
                AND le.wallet_id=?
                AND le.amount_minor < 0
            )
            AND NOT EXISTS (
                SELECT 1
                FROM transactions r
                WHERE r.reversal_of_transaction_id=t.transaction_id
                AND r.transaction_type='reversal'
            )
            """,
            (kind, wallet_id)
        ).fetchone()

        return int(row["spent"])
