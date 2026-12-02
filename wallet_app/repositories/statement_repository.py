
class StatementRepository:
    """
    Read-only repository for wallet statements
    and administrator transaction reports.
    """

    def get_wallet(self, conn, wallet_id):
        return conn.execute(
            """
            SELECT *
            FROM wallets
            WHERE wallet_id=?
            """,
            (wallet_id,)
        ).fetchone()

    def get_entries(
        self,
        conn,
        wallet_id,
        start_date=None,
        end_date=None
    ):
        where = ["le.wallet_id=?"]
        params = [wallet_id]

        if start_date is not None:
            where.append("date(le.created_at)>=date(?)")
            params.append(start_date)

        if end_date is not None:
            where.append("date(le.created_at)<=date(?)")
            params.append(end_date)

        query = """
            SELECT
                le.entry_id,
                le.transaction_id,
                le.amount_minor,
                le.created_at,
                t.transaction_type,
                t.description,
                t.amount_minor AS transaction_amount_minor,
                t.reversal_of_transaction_id,
                COALESCE(
                    original.transaction_type,
                    t.transaction_type
                ) AS effective_transaction_type

            FROM ledger_entries le

            JOIN transactions t
                ON t.transaction_id=le.transaction_id

            LEFT JOIN transactions original
                ON original.transaction_id =
                   t.reversal_of_transaction_id

            WHERE {}
            ORDER BY le.entry_id
        """.format(" AND ".join(where))

        return conn.execute(query, params).fetchall()

    def opening_balance(
        self,
        conn,
        wallet_id,
        start_date=None
    ):
        if start_date is None:
            return 0

        row = conn.execute(
            """
            SELECT COALESCE(SUM(amount_minor), 0) AS opening
            FROM ledger_entries
            WHERE wallet_id=?
            AND date(created_at)<date(?)
            """,
            (wallet_id, start_date)
        ).fetchone()

        return int(row["opening"])

    # transfer_totals can be omitted
    def transfer_totals(
        self,
        conn,
        wallet_id,
        start_date=None,
        end_date=None
    ):
        row = conn.execute(
            """
            SELECT
                COALESCE(
                    SUM(
                        CASE
                            WHEN le.amount_minor > 0
                            THEN t.amount_minor
                            ELSE 0
                        END
                    ), 0
                ) AS incoming,

                COALESCE(
                    SUM(
                        CASE
                            WHEN le.amount_minor < 0
                            THEN t.amount_minor
                            ELSE 0
                        END
                    ), 0
                ) AS outgoing

            FROM ledger_entries le

            JOIN transactions t
                ON t.transaction_id=le.transaction_id

            WHERE le.wallet_id=?
            AND t.transaction_type='transfer'

            AND (
                ? IS NULL
                OR date(t.created_at)>=date(?)
            )

            AND (
                ? IS NULL
                OR date(t.created_at)<=date(?)
            )
            """,
            (
                wallet_id,
                start_date,
                start_date,
                end_date,
                end_date
            )
        ).fetchone()

        return {
            "incoming": int(row["incoming"]),
            "outgoing": int(row["outgoing"])
        }

    def fees_paid(
        self,
        conn,
        wallet_id,
        start_date=None,
        end_date=None
    ):
        row = conn.execute(
            """
            SELECT COALESCE(
                SUM(j.credit_minor-j.debit_minor),
                0
            ) AS fees

            FROM journal_lines j

            JOIN transactions t
                ON t.transaction_id=j.transaction_id

            WHERE j.account_code='fee_revenue'
            AND j.account_id=?

            AND (
                ? IS NULL
                OR date(t.created_at)>=date(?)
            )

            AND (
                ? IS NULL
                OR date(t.created_at)<=date(?)
            )
            """,
            (
                wallet_id,
                start_date,
                start_date,
                end_date,
                end_date
            )
        ).fetchone()

        return int(row["fees"])

    def admin_transactions(self, conn):
        return conn.execute(
            """
            SELECT
                t.transaction_id,
                t.transaction_type,
                t.amount_minor,
                t.status,
                w.state AS workflow_state,
                t.created_at,
                t.description

            FROM transactions t

            LEFT JOIN transaction_workflows w
                ON w.transaction_id=t.transaction_id

            ORDER BY t.transaction_id
            """
        ).fetchall()
