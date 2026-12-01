"""Lossless, bounded encoding for optional archived research features."""
import base64
import binascii
import json
import zlib

CODEC = 'json-zlib-base64-v1'
MAX_RAW_BYTES = 64 * 1024
MAX_PACKED_BYTES = 128 * 1024


def encode(features):
    raw = json.dumps(features, ensure_ascii=False, allow_nan=False,
                     separators=(',', ':')).encode('utf-8')
    if len(raw) > MAX_RAW_BYTES:
        raise ValueError('Research feature payload too large')
    packed = {'codec': CODEC, 'data': base64.b64encode(zlib.compress(raw, 6)).decode('ascii')}
    # Small snapshots need not be compressed.
    return packed if len(json.dumps(packed, separators=(',', ':')).encode()) < len(raw) else features


def decode(value):
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError('Invalid research feature payload')
    if 'codec' not in value:
        return value  # legacy plain JSON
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
