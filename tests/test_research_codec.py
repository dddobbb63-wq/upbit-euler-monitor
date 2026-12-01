import base64,json,unittest,zlib
from surge.research_codec import CODEC,COLUMNS,FRAMES,FIELDS,QUALITY,MAX_RAW_BYTES,encode,decode
from surge.storage_benchmark import benchmark

class CodecTests(unittest.TestCase):
    def test_lossless_large(self):
        f={'version':1,'frames':{n:{'rsi':42.123456789,'rvol20':None,'flag':False,'name':'한글'} for n in ('m15','h1','h4','day')}}
        p=encode(f)
        self.assertEqual(p['codec'],CODEC)
        self.assertEqual(decode(p),f)
    def test_legacy_missing_and_small(self):
        self.assertIsNone(decode(None))
        self.assertEqual(decode({'version':1}),{'version':1})
        self.assertEqual(encode({'version':1}),{'version':1})
    def test_reject_invalid_or_unknown(self):
        for f in ({'codec':'unknown','data':'a'}, {'codec':CODEC,'data':'%%%'},
                  {'codec':CODEC,'data':base64.b64encode(b'bad').decode()}, []):
            with self.assertRaises(ValueError):decode(f)
    def test_reject_oversized_and_trailing(self):
        with self.assertRaises(ValueError):encode({'x':'a'*MAX_RAW_BYTES})
        for data in (zlib.compress(b'a'*(MAX_RAW_BYTES+1)),zlib.compress(b'{}')+b'extra',zlib.compress(b'{}')[:-1]):
            with self.assertRaises(ValueError):decode({'codec':CODEC,'data':base64.b64encode(data).decode()})
    def canonical(self, verified=False):
        flow={'status':'verified' if verified else 'missing','reason':None}
        if verified:
            flow.update(cvd_krw=12345.6789,buy_value_share=.625)
        return {'version':1,
                'frames':{n:{k:(None if i%3==0 else False if i%3==1 else 1.23456789012345)
                             for i,k in enumerate(FIELDS)} for n in FRAMES},
                'quality':{n:dict(zip(QUALITY,(200,'한글'))) for n in FRAMES},
                'trade_flow':flow,'last_24h_closed_return':-.125}

    def test_column_roundtrip(self):
        for verified in (False,True):
            raw=self.canonical(verified)
            packed=encode(raw)
            self.assertEqual(packed['codec'],COLUMNS)
            self.assertEqual(decode(packed),raw)
            self.assertEqual(json.dumps(decode(packed),sort_keys=True),
                             json.dumps(raw,sort_keys=True))

    def test_columns_schema_change_falls_back(self):
        raw=self.canonical()
        raw['frames']['h1']['new_metric']=42
        packed=encode(raw)
        self.assertNotEqual(packed.get('codec'),COLUMNS)
        self.assertEqual(decode(packed),raw)

    def test_columns_reject_bad_shapes(self):
        from copy import deepcopy
        good=encode(self.canonical(True))
        for mutator in (lambda d:d[0][0].pop(),lambda d:d[1].pop(),
                        lambda d:d[2].pop(),lambda d:d[2].__setitem__(0,'missing'),
                        lambda d:d[0][0].__setitem__(0,{})):
            bad=deepcopy(good)
            mutator(bad['data'])
            with self.assertRaises(ValueError):
                decode(bad)

    def test_benchmark_roundtrip(self):
        rows=[{'market':'KRW-A','timeframes':{'h1':{'rsi':42.123}},'trade_flow':{'status':'missing'}}]
        result=benchmark(rows,2)
        self.assertTrue(result['roundtrip_exact'])
        self.assertEqual(result['markets'],1)
        self.assertLess(result['compact']['score_json_bytes_per_hour'],result['plain']['score_json_bytes_per_hour'])
    def test_benchmark_rejects_empty_or_legacy(self):
        for rows in ([],[{'market':'KRW-A'}]):
            with self.assertRaises(ValueError):benchmark(rows)

if __name__=='__main__':
    unittest.main()
