import unittest
from surge.backup_schedule import slot
from surge.market import utc
from datetime import datetime
class BackupScheduleTests(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(slot(utc('2026-12-01T17:59:59Z')),'2026-12-01T00')
        self.assertEqual(slot(utc('2026-12-01T18:00:00Z')),'2026-12-01T18')
        self.assertEqual(slot(utc('2026-12-02T00:00:00Z')),'2026-12-02T00')
    def test_seoul_conversion(self):
        self.assertEqual(slot(utc('2026-12-02T03:00:00+09:00')),'2026-12-01T18')
        with self.assertRaises(ValueError):slot(datetime(2026,12,1))
