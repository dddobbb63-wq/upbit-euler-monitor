import unittest
from io import BytesIO
from urllib.error import HTTPError
from unittest.mock import patch
from surge.altcoin_coverage import listing,mapped,pair,PROJECTS,MAX_CALLS,discover_binance
from surge.cross_venue import fetch_pair,ASSETS

class CoverageTests(unittest.TestCase):
    def test_frozen_cohort_preserved(self):
        self.assertEqual(len(ASSETS),8)
        self.assertEqual(len(PROJECTS),17)
        self.assertEqual(MAX_CALLS,88)
        self.assertEqual(pair('UNI','coinbase'),'UNI-USD')
        self.assertEqual(pair('AAVE','upbit'),'KRW-AAVE')
        with self.assertRaises(ValueError):pair('FAKE','upbit')
    def test_domestic_name_and_warning(self):
        row={'market':'KRW-UNI','english_name':'Uniswap','market_event':{'warning':False,'caution':{}}}
        self.assertEqual(mapped('UNI','upbit',listing('upbit',[row])),'provisional_mapping')
        self.assertEqual(mapped('UNI','upbit',listing('upbit',[dict(row,english_name='Other')])),'project_name_unconfirmed')
        self.assertEqual(mapped('UNI','upbit',listing('upbit',[dict(row,market_event={'warning':True})])),'market_caution')
        self.assertEqual(mapped('UNI','upbit',{}),'pair_not_listed')
        self.assertEqual(mapped('UNI','upbit',None),'listing_unavailable')
    def test_foreign_pair_checks(self):
        row={'symbol':'UNIUSDT','status':'TRADING','baseAsset':'UNI','quoteAsset':'USDT','isSpotTradingAllowed':True}
        self.assertEqual(mapped('UNI','binance',listing('binance',{'symbols':[row]})),'provisional_mapping')
        self.assertEqual(mapped('UNI','binance',listing('binance',{'symbols':[dict(row,baseAsset='OTHER')]})),'pair_identity_mismatch')
        self.assertEqual(mapped('UNI','binance',listing('binance',{'symbols':[dict(row,status='BREAK')]})),'pair_not_trading')
        coin={'id':'UNI-USD','status':'online','trading_disabled':False,'base_currency':'UNI','quote_currency':'USD'}
        self.assertEqual(mapped('UNI','coinbase',listing('coinbase',[coin])),'provisional_mapping')
        self.assertEqual(mapped('UNI','coinbase',listing('coinbase',[dict(coin,cancel_only=True)])),'pair_not_trading')
    def test_binance_individual_lookup(self):
        err=HTTPError('https://example.com',400,'bad',{},BytesIO(b'{"code":-1121}'))
        with patch('surge.altcoin_coverage.get',side_effect=err) as g:
            self.assertEqual(discover_binance('UNI'),{})
            self.assertEqual(g.call_args.kwargs['symbol'],'UNIUSDT')
        err=HTTPError('https://example.com',400,'bad',{},BytesIO(b'{"code":-1000}'))
        with patch('surge.altcoin_coverage.get',side_effect=err):
            with self.assertRaises(HTTPError):discover_binance('UNI')
    def test_duplicate_and_request_bounds(self):
        r={'market':'KRW-UNI','english_name':'Uniswap'}
        with self.assertRaises(ValueError):listing('upbit',[r,r])
        with patch('surge.cross_venue.get') as g:
            with self.assertRaises(ValueError):fetch_pair('upbit','KRW-UNI',0,60300)
            g.assert_not_called()
if __name__=='__main__':unittest.main()
