"""Generate the RV There Yet? checkpoint saves: saves/NAME.zip for the page, dist/ for the release.

    python tools/checkpoint-saves/generate.py     (Python 3.10+, no dependencies)

A run is a pair of UE5 GVAS files: NAME.sav (checkpoint, RV contents) and NAME.meta.sav
(what the save list shows). templates/ holds one scrubbed start-of-map pair per map:
no player ID, cosmetics or play times. items.json maps each RV attach slot type to the
item classes put in it, in slot order.
"""
import json, re, struct, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ALL = ROOT / 'dist' / 'rv-checkpoint-saves.zip'  # release asset, not committed
EACH = ROOT / 'saves'  # one zip per save and per map, linked from the page
# code, level asset, last checkpoint index (from the BP_CheckPoint actors in each map)
MAPS = [('MV', 'RideMap', 17), ('YB', 'SnowLevel', 14), ('SB', 'JungleLevel', 22)]
INT = ('IntProperty', [])
INSTALL = (HERE / 'INSTALL.txt').read_bytes().replace(b'\r\n', b'\n')
TICKS_2026 = 639028224000000000  # 2026-01-01T00:00:00Z in .NET-style ticks
MINUTE = 60 * 10_000_000


def fstr(s):
    b = s.encode('ascii') + b'\0'
    return struct.pack('<i', len(b)) + b


class Reader:
    def __init__(self, data, pos=0):
        self.data, self.pos = data, pos

    def take(self, n):
        assert 0 <= n <= len(self.data) - self.pos, (n, self.pos)
        self.pos += n
        return self.data[self.pos - n:self.pos]

    def i32(self):
        return struct.unpack('<i', self.take(4))[0]

    def fstr(self):
        return self.take(self.i32())[:-1].decode('ascii')

    def type(self):
        return self.fstr(), [self.type() for _ in range(self.i32())]


def type_bytes(t):
    return fstr(t[0]) + struct.pack('<i', len(t[1])) + b''.join(map(type_bytes, t[1]))


def parse(data):
    """-> header bytes, [[name, type, flags, extra, value], ...], trailing bytes"""
    end = re.search(rb'/Game/Ride/Game/BP_\w+\.BP_\w+_C\0', data).end() + 1
    r, props = Reader(data, end), []
    while (name := r.fstr()) != 'None':
        typ, size, flags = r.type(), r.i32(), r.take(1)[0]
        assert not flags & 4, 'property extensions are not supported'
        extra = r.take(4 * bool(flags & 1) + 16 * bool(flags & 2))
        props.append([name, typ, flags, extra, r.take(size)])
    return data[:end], props, data[r.pos:]


def build(header, props, tail):
    return header + b''.join(
        fstr(n) + type_bytes(t) + struct.pack('<i', len(v)) + bytes([f]) + x + v for n, t, f, x, v in props
    ) + fstr('None') + tail


def prop(props, name):
    return next((p for p in props if p[0] == name), None)


def rv_contents(level, items):
    slots = [(f'/Game/Ride/Maps/{level}.{level}:PersistentLevel.BP_Interactable_AttachPoint_{kind}_C_{i}', cls)
             for kind, classes in items.items() for i, cls in enumerate(classes)]
    return struct.pack('<ii', 0, len(slots)) + b''.join(fstr(k) + fstr(c) for k, c in slots)


def generate():
    items, files, order = json.loads((HERE / 'items.json').read_text()), {}, 0
    for code, level, last in MAPS:
        run, meta = ((HERE / 'templates' / f'{code}{ext}').read_bytes() for ext in ('.sav', '.meta.sav'))
        assert build(*parse(run)) == run and build(*parse(meta)) == meta
        for cp in range(last + 1):
            name = f'{code}-CP{cp:02d}'
            h, p, t = parse(run)
            prop(p, 'AttachpointSave')[4] = rv_contents(level, items)
            prop(p, 'SessionName')[4] = fstr(name)
            mh, mp, mt = parse(meta)
            prop(mp, 'SessionName')[4] = fstr(name)
            # Later saves get older dates so the list reads in checkpoint order.
            prop(mp, 'LastPlayedUTC')[4] = struct.pack('<q', TICKS_2026 - order * MINUTE)
            if cp:  # the game leaves 0 out
                value = struct.pack('<i', cp)
                p.append(['CurrentCheckpoint', INT, 0, b'', value])
                mp.insert([x[0] for x in mp].index('Playtime') + 1, ['Checkpoint', INT, 0, b'', value])
            files[f'{name}.sav'], files[f'{name}.meta.sav'] = build(h, p, t), build(mh, mp, mt)
            order += 1
    return files


def write_zip(path, files):
    path.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in [('INSTALL.txt', INSTALL), *files.items()]:
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, data)


def main():
    files = generate()
    for name, data in files.items():
        assert build(*parse(data)) == data, name
        assert not re.search(rb'7656119\d{10}|STEAM', data), f'player ID in {name}'
    write_zip(ALL, files)
    runs = [n[:-4] for n in files if not n.endswith('.meta.sav')]
    for run in runs:
        write_zip(EACH / f'{run}.zip', {n: files[n] for n in (f'{run}.sav', f'{run}.meta.sav')})
    for level in sorted({run[:2] for run in runs}):
        write_zip(EACH / f'{level}-all.zip', {n: d for n, d in files.items() if n.startswith(level)})
    print(f'{len(runs)} saves, {ALL.stat().st_size} bytes: {ALL}')


if __name__ == '__main__':
    main()
