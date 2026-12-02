
class WorkflowRepository:

    def get_state(self, conn, transaction_id):
        return conn.execute(
            """
            SELECT *
            FROM transaction_workflows
            WHERE transaction_id=?
            """,
            (transaction_id,)
        ).fetchone()

    def update_state(self, conn, transaction_id, new_state):
        return conn.execute(
            """
            UPDATE transaction_workflows
            SET state=?,
                updated_at=CURRENT_TIMESTAMP
            WHERE transaction_id=?
            """,
            (new_state, transaction_id)
        ).rowcount

    def add_state_event(
        self,
        conn,
        transaction_id,
        old_state,
        new_state,
        actor_user_id=None,
        reason=None
    ):
        conn.execute(
            """
            INSERT INTO transaction_state_events(
                transaction_id,
                old_state,
                new_state,
                actor_user_id,
                reason
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                transaction_id,
                old_state,
                new_state,
                actor_user_id,
                reason
            )
        )
