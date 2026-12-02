
class AuditRepository:

    def create(
        self,
        conn,
        actor,
        action,
        entity_type,
        entity_id=None,
        old_value=None,
        new_value=None,
        reason=None,
        correlation_id=None
    ):
        conn.execute(
            """
            INSERT INTO audit_logs(
                actor_user_id,
                action,
                entity_type,
                entity_id,
                old_value,
                new_value,
                reason,
                correlation_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                actor,
                action,
                entity_type,
                str(entity_id) if entity_id is not None else None,
                old_value,
                new_value,
                reason,
                correlation_id
            )
        )

    def list_all(self, conn, limit=200):
        return conn.execute(
            """
            SELECT *
            FROM audit_logs
            ORDER BY audit_id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
