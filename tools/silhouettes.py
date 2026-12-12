"""Project distant gameplay meshes without textures to check unit recognition.

Run python3 tools/silhouettes.py output.png [older-objects3d-directory].
Each outline fits the same box so the comparison doesn't depend on unit size.
"""
from itertools import combinations
from math import cos, sin, radians
from pathlib import Path
from struct import unpack_from
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1] / 'games/CalderaCommand.sdd'
NAMES = ('pike', 'anvil', 'breaker', 'jackal', 'warden',
         'lynx', 'locust', 'harrow', 'skate', 'osprey')


def silhouette(directory, name, rest, width=144):
    data = (directory / (name+'.s3o')).read_bytes()
    triangles = []

    def visit(ptr, origin, basis):
        n, count, table, nv, vs, _, _, ni, ix, _, x, y, z = unpack_from('<10i3f', data, ptr)
        label = data[n:data.index(b'\0', n)].decode()
        origin = origin + basis @ [x,y,z]
        if label == 'pitch' and name in rest:
            c,s = cos(rest[name]),sin(rest[name])
            basis = basis @ [[1,0,0],[0,c,-s],[0,s,c]]
        if label.startswith('far_'):
            v = np.frombuffer(data, '<f4', nv*8, vs).reshape(-1,8)[:,:3]
            faces = np.frombuffer(data, '<u4', ni, ix).reshape(-1,3)
            triangles.append((v @ basis.T + origin)[faces])
        for child in unpack_from(f'<{count}i', data, table):
            visit(child, origin, basis)

    visit(unpack_from('<i', data, 36)[0], np.zeros(3), np.eye(3))
    # Orthographic projection, 40 degrees above the ground.
    a,b = radians(54),radians(40)
    uv = np.concatenate(triangles) @ np.array([
        [cos(a),-sin(a)*sin(b)], [0,-cos(b)], [sin(a),cos(a)*sin(b)]])
    uv -= uv.min(axis=(0,1))
    extent = uv.max(axis=(0,1))
    uv = (uv-extent/2) * ((width-6)*3/extent.max()) + width*1.5
    mask = Image.new('L', (width*3, width*3))
    draw = ImageDraw.Draw(mask)
    for tri in uv.astype(int).reshape(-1,6).tolist():
        draw.polygon(tri, fill=255)
    return mask.resize((width, width), Image.Resampling.LANCZOS)


def sheet(path, prior=None):
    old = (Path(prior), {'breaker':-.46}) if prior else None
    images = [(ROOT/'objects3d', {'breaker':-.16, 'lynx':1.18})]
    if old:
        images.insert(0,old)
    rows = 2*len(images)
    bg = Image.new('RGB', (1170, 104+rows*162+104), '#101c25')
    draw = ImageDraw.Draw(bg)
    def label(x,y,text,size,ink,anchor='lm'):
        font = ImageFont.truetype(str(ROOT/'ui/Rajdhani-Bold.ttf'), size)
        draw.text((x,y),text,ink,font,anchor=anchor)

    label(40,44,'CALDERA COMMAND',36,'#ecf1f4')
    label(1130,44,'DISTANT MESHES    /    NORMALIZED SIZE',23,'#83c9d6','rm')
    for r,(directory,angle) in enumerate(images):
        outlines = {}
        for i,name in enumerate(NAMES):
            column,group = i%5,i//5
            x = 230+column*190
            y = 90+group*(162*len(images)+52)+r*162
            if column == 0:
                draw.line((38,y-13,1132,y-13),'#30414a')
                label(40,y+71,'ALPHA 8' if directory==prior else 'ALPHA 9',27,
                      '#aab6c1' if r==0 and old else '#5edce8')
            outline = silhouette(directory,name,angle)
            outlines[name] = np.array(outline)>127
            bg.paste('#a0acb8' if r==0 and old else '#e1f3f5',(x-72,y,x+72,y+144),outline)
            if r==len(images)-1:
                label(x,y+163,name.upper(),22,'#5edce8','mm')
        # Pairwise overlap is a diagnostic for this angle, not a human test.
        scores = [(np.sum(a&b)/np.sum(a|b),i,j)
                  for (i,a),(j,b) in combinations(outlines.items(),2)]
        print(directory,'closest pair',max(scores),'mean overlap',np.mean([s[0] for s in scores]))
    bg.save(path)


if __name__ == '__main__':
    sheet(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else None)
