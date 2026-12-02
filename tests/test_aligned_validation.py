import sqlite3
import unittest
from surge.aligned_trial import plan_capture
from surge.history_inventory import inventory
from surge.market import iso

class ValidationTests(unittest.TestCase):
    def test_capture_budget(self):
        self.assertEqual(plan_capture(3600,3600),1080)
        self.assertEqual(plan_capture(3600,6900),1080)
        for now in (3599,6961,8101):
            with self.assertRaises(RuntimeError):
                plan_capture(3600,now)

    def test_inventory_separates_coverage_and_published(self):
        with sqlite3.connect(':memory:') as db:
            db.executescript("""
                CREATE TABLE candles(market,frame,t);
                CREATE TABLE coverage(market,frame,start,end);
                CREATE TABLE scores(as_of,market);
                CREATE TABLE publications(as_of,published_at);
            """)
            end=172800;start=86400
            db.executemany('INSERT INTO coverage VALUES(?,?,?,?)',[
                ('KRW-A','h1',start,start+43200),
                ('KRW-A','h1',start+36000,end),
                ('KRW-B','h1',start+1,end)])
            db.executemany('INSERT INTO candles VALUES(?,?,?)',[
                ('KRW-A','h1',t) for t in range(start,end,3600)])
            db.executemany('INSERT INTO scores VALUES(?,?)',[
                (start,'KRW-A'),(start+3600,'KRW-A'),(start+7200,'KRW-A')])
            db.executemany('INSERT INTO publications VALUES(?,?)',[
                (start,iso(start+300)),(start+7200,iso(end+1))])
            r=inventory(db,end,1)
            self.assertEqual(r['published_cohorts_in_window'],1)
            self.assertEqual(r['unacknowledged_score_hours'],1)
            h=r['frames']['h1']
            self.assertEqual(h['markets_with_full_range'],1)
            self.assertEqual(h['markets_with_full_observed_bars'],1)
            self.assertEqual(h['by_market']['KRW-B']['covered_slots'],23)
            self.assertEqual(r['microstructure_history'],'not_in_verified_candle_archive')

if __name__=='__main__':unittest.main()
