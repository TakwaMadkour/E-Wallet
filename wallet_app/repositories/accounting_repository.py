
class AccountingRepository:

    def add_lines(self, conn, transaction_id, lines):
        for line in lines:
            conn.execute(
                """
                INSERT INTO journal_lines(
                    transaction_id,
                    account_code,
                    account_id,
                    debit_minor,
                    credit_minor
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    transaction_id,
                    line["account_code"],
                    line.get("account_id"),
                    int(line.get("debit", 0)),
                    int(line.get("credit", 0))
                )
            )

    def get_by_transaction(self, conn, transaction_id):
        return conn.execute(
            """
            SELECT *
            FROM journal_lines
            WHERE transaction_id=?
            ORDER BY line_id
            """,
            (transaction_id,)
        ).fetchall()

    def trial_balance(self, conn):
        return conn.execute(
            """
            SELECT
                account_code,
                SUM(debit_minor) AS debit_minor,
                SUM(credit_minor) AS credit_minor
            FROM journal_lines
            GROUP BY account_code
            ORDER BY account_code
            """
        ).fetchall()

    def unbalanced_transactions(self, conn):
        return conn.execute(
            """
            SELECT
                transaction_id,
                SUM(debit_minor) AS debits,
                SUM(credit_minor) AS credits,
                COUNT(*) AS line_count
            FROM journal_lines
            GROUP BY transaction_id
            HAVING debits != credits OR line_count < 2
            """
        ).fetchall()

    def wallet_liability_balance(self, conn, wallet_id):
        row = conn.execute(
            """
            SELECT COALESCE(
                SUM(credit_minor - debit_minor), 0
            ) AS balance
            FROM journal_lines
            WHERE account_code='wallet_liability'
            AND account_id=?
            """,
            (wallet_id,)
        ).fetchone()

        return int(row["balance"])
