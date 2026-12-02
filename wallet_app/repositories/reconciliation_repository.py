
class ReconciliationRepository:

    def create_run(self, conn, status, discrepancies):
        import json

        cur = conn.execute(
            """
            INSERT INTO reconciliation_runs(
                status,
                discrepancies
            )
            VALUES (?, ?)
            """,
            (
                status,
                json.dumps(discrepancies, sort_keys=True)
            )
        )

        return cur.lastrowid

    def get_run(self, conn, run_id):
        return conn.execute(
            """
            SELECT *
            FROM reconciliation_runs
            WHERE run_id=?
            """,
            (run_id,)
        ).fetchone()

    def list_runs(self, conn, limit=100):
        return conn.execute(
            """
            SELECT *
            FROM reconciliation_runs
            ORDER BY run_id DESC
            LIMIT ?
            """,
            (limit,)
        ).fetchall()
