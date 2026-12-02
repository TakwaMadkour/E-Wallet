
class NotificationRepository:

    def create(
        self,
        conn,
        user_id,
        kind,
        title,
        message,
        transaction_id=None
    ):
        cur = conn.execute(
            """
            INSERT INTO notifications(
                user_id,
                notification_type,
                title,
                message,
                transaction_id
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                kind,
                title,
                message,
                transaction_id
            )
        )

        return cur.lastrowid

    def list_for_user(self, conn, user_id, limit=100):
        return conn.execute(
            """
            SELECT *
            FROM notifications
            WHERE user_id=?
            ORDER BY notification_id DESC
            LIMIT ?
            """,
            (user_id, limit)
        ).fetchall()

    def mark_read(self, conn, notification_id, user_id):
        return conn.execute(
            """
            UPDATE notifications
            SET is_read=1
            WHERE notification_id=?
            AND user_id=?
            """,
            (notification_id, user_id)
        ).rowcount
