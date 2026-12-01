"""Lossless, bounded encoding for optional archived research features."""
import base64
import binascii
import json
import math
import zlib

CODEC = 'json-zlib-base64-v1'
COLUMNS = 'research-columns-v1'
FRAMES = ('m15','h1','h4','day')
FIELDS = ('return_1','rvol20','rsi','macd_hist','atr','vwap20','close',
          'bb_prior_width_percentile','cmf','obv_trend20','btc_relative_strength',
          'breakout20','bb_squeeze_release')
QUALITY = ('contiguous','api_error')
FLOW = ('status','reason','cvd_krw','buy_value_share')
ROOT = ('version','frames','quality','trade_flow','last_24h_closed_return')
MAX_RAW_BYTES = 64 * 1024
MAX_PACKED_BYTES = 128 * 1024


def encode_zlib(features):
    raw = json.dumps(features, ensure_ascii=False, allow_nan=False,
                     separators=(',', ':')).encode('utf-8')
    if len(raw) > MAX_RAW_BYTES:
        raise ValueError('Research feature payload too large')
    packed = {'codec': CODEC, 'data': base64.b64encode(zlib.compress(raw, 6)).decode('ascii')}
    # Small snapshots need not be compressed.
    return packed if len(json.dumps(packed, separators=(',', ':')).encode()) < len(raw) else features


def scalar(value):
    return value is None or type(value) in (str, bool, int) or (
        type(value) is float and math.isfinite(value))


def row_values(row, fields):
    if not isinstance(row, dict) or set(row) != set(fields):
        raise ValueError('Unexpected research column schema')
    values = [row[k] for k in fields]
    if not all(map(scalar, values)):
        raise ValueError('Non-scalar research column')
    return values


def decode_columns(value):
    data = value['data']
    if (not isinstance(data, list) or len(data) != 4 or
            not all(isinstance(x, list) for x in data[:3]) or
            len(data[0]) != len(FRAMES) or len(data[1]) != len(FRAMES) or
            len(data[2]) not in (2,4) or not scalar(data[3])):
        raise ValueError('Invalid research column payload')
    def unpack(rows, keys):
        if any(not isinstance(row, list) or len(row) != len(keys)
               or not all(map(scalar,row)) for row in rows):
            raise ValueError('Invalid research column rows')
        return dict(zip(FRAMES,(dict(zip(keys,row)) for row in rows)))
    if not all(map(scalar,data[2])):
        raise ValueError('Invalid research flow columns')
    if (data[2][0] == 'verified') != (len(data[2]) == 4):
        raise ValueError('Invalid verified flow schema')
    result = {'version':1,'frames':unpack(data[0],FIELDS),
              'quality':unpack(data[1],QUALITY),
              'trade_flow':dict(zip(FLOW,data[2])),
              'last_24h_closed_return':data[3]}
    if len(json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()) > MAX_RAW_BYTES:
        raise ValueError('Research feature payload too large')
    return result


def encode(features):
    raw = json.dumps(features,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    if len(raw) > MAX_RAW_BYTES:
        raise ValueError('Research feature payload too large')
    # Fixed columns omit repeated keys, preserving text redundancy across rows
    # for archive compression. Noncanonical schemas keep the legacy codec.
    try:
        if (not isinstance(features,dict) or set(features)!=set(ROOT) or
                type(features['version']) is not int or features['version']!=1):
            raise ValueError('Unknown feature schema')
        frames,quality,flow=features['frames'],features['quality'],features['trade_flow']
        if (not all(isinstance(x,dict) for x in (frames,quality,flow)) or
                set(frames)!=set(FRAMES) or set(quality)!=set(FRAMES)):
            raise ValueError('Unknown frame schema')
        packed={'codec':COLUMNS,'data':[
            [row_values(frames[n],FIELDS) for n in FRAMES],
            [row_values(quality[n],QUALITY) for n in FRAMES],
            row_values(flow,FLOW if flow.get('status')=='verified' else FLOW[:2]),
            features['last_24h_closed_return']]}
        if decode_columns(packed)!=features:
            raise ValueError('Research column roundtrip mismatch')
        return packed if len(json.dumps(packed,ensure_ascii=False,separators=(',',':')).encode()) < len(raw) else features
    except (ValueError,TypeError,KeyError):
        return encode_zlib(features)


def decode(value):
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError('Invalid research feature payload')
    if 'codec' not in value:
        return value  # legacy plain JSON
    if value.get('codec') == COLUMNS and set(value) == {'codec','data'}:
        return decode_columns(value)
    if value.get('codec') != CODEC or set(value) != {'codec', 'data'}:
        raise ValueError('Unknown research feature codec')
    data = value['data']
    if not isinstance(data, str) or len(data) > MAX_PACKED_BYTES:
        raise ValueError('Invalid compressed research feature size')
    try:
        packed = base64.b64decode(data, validate=True)
        decoder = zlib.decompressobj()
        raw = decoder.decompress(packed, MAX_RAW_BYTES + 1)
        if (len(raw) > MAX_RAW_BYTES or decoder.unconsumed_tail or
                decoder.unused_data or not decoder.eof):
            raise ValueError('Invalid or oversized compressed research feature payload')
        result = json.loads(raw)
    except (binascii.Error, zlib.error, UnicodeError, ValueError) as exc:
        raise ValueError('Corrupt research feature payload') from exc
    if not isinstance(result, dict) or 'codec' in result:
        raise ValueError('Invalid decoded research features')
    return result
