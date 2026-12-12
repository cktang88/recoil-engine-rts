"""Extract the terrain inputs from qray and eronoobos' CC BY 3.0 Spring map.
Run with the directory containing DesertNeedleSmallV041.smf and .smt.
See maps/NeedlePass.sdd/ATTRIBUTION.md for version, credits, and license.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import unpack_from
import sys
import numpy as np
from PIL import Image

dest = Path(__file__).parent
source = Path(sys.argv[1]) / 'DesertNeedleSmallV041'
data = source.with_suffix('.smf').read_bytes()
assert sha256(data).hexdigest() == 'bb58e797dd5bb51f0ccdb89fc902e179eec7fb0aeadd97bac2cf555ef6dc5793'
height, _, tiles = unpack_from('<3I', data, 52)
field = np.frombuffer(data, '<u2', 769*897, height).reshape(769,897)
Image.fromarray(field).save(dest/'needle-height.png')
lookup = data.index(b'\0', tiles+12)+1
indices = np.frombuffer(data, '<u4', 224*192, lookup)
atlas = np.fromfile(source.with_suffix('.smt'), dtype='u1', offset=32).reshape(-1,680)
# Reconstruct the original top mip in DXT1 block order.
raw = atlas[indices,:512].reshape(192,224,8,8,8).transpose(0,2,1,3,4).tobytes()
header = BytesIO()
Image.new('RGB',(7168,6144)).save(header,format='DDS',pixel_format='DXT1')
texture = Image.open(BytesIO(header.getvalue()[:128]+raw))
texture.convert('RGB').resize((4096,4096),Image.Resampling.LANCZOS).save(dest/'needle-color.jpg',quality=93)
