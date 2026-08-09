import tempfile
import unittest
from pathlib import Path

import langGraphAgent
import transaction_db


class TransactionDBTests(unittest.TestCase):
    def setUp(self):
        self.db_path = Path(tempfile.gettempdir()) / "test_transactions.db"
        if self.db_path.exists():
            self.db_path.unlink()
        transaction_db.DATABASE_PATH = str(self.db_path)
        transaction_db.init_db()

    def test_init_db_creates_seed_rows(self):
        rows = transaction_db.fetch_all_transactions()
        self.assertGreaterEqual(len(rows), 3)

    def test_query_by_id(self):
        result = transaction_db.get_transaction_details("1001")
        self.assertTrue(result)
        self.assertEqual(result["transid"], 1001)

    def test_agent_returns_transaction_details(self):
        response = langGraphAgent.multiAgentAgent("Show me transaction 1002")
        self.assertIn("1002", response)
        self.assertIn("Alice", response)


if __name__ == "__main__":
    unittest.main()
