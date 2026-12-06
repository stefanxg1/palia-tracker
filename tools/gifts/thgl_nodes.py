"""Decode palia.th.gl map node files (cbor-x packed CBOR) into {type: {map: count}}.
Usage: thgl_nodes.py <dir with *.raw> -> prints JSON. Files: https://cdn.th.gl/palia/nodes/<Map>.<hash>.raw
(the hashes are listed in the HTML of https://palia.th.gl/maps/Kilima%20Village)."""
import json, struct, sys, glob, os

class D:
    def __init__(s, b): s.b, s.i, s.rec, s.shared = b, 0, {}, []
    def arg(s, ai):
        if ai < 24: return ai
        n = {24: 1, 25: 2, 26: 4, 27: 8}[ai]; v = int.from_bytes(s.b[s.i:s.i + n], "big"); s.i += n; return v
    def item(s):
        ib = s.b[s.i]; s.i += 1; mt, ai = ib >> 5, ib & 31
        if mt == 0: return s.arg(ai)
        if mt == 1: return -1 - s.arg(ai)
        if mt in (2, 3):
            n = s.arg(ai); v = s.b[s.i:s.i + n]; s.i += n; return v.decode("utf-8", "replace") if mt == 3 else v
        if mt == 4: return [s.item() for _ in range(s.arg(ai))]
        if mt == 5:
            d = {}
            for _ in range(s.arg(ai)): k = s.item(); d[k if isinstance(k, (str, int)) else str(k)] = s.item()
            return d
        if mt == 6:
            t = s.arg(ai)
            if t == 0xDFFF:  # record definition: [id, keys, ...first values]
                a = s.item(); rid, keys = a[0], a[1]; s.rec[rid] = keys; return dict(zip(keys, a[2:]))
            if 0xE000 <= t <= 0xEFFF and t in s.rec:
                v = s.item(); return dict(zip(s.rec[t], v))
            if t == 3 and s.b[s.i] >> 5 == 4:  # packed: [shared strings, ..., data]; simple(n) points into the shared list
                ib = s.b[s.i]; s.i += 1; cnt = s.arg(ib & 31); s.shared = s.item()
                return [s.shared] + [s.item() for _ in range(cnt - 1)]
            return s.item()
        if mt == 7:
            if ai < 20: return s.shared[ai] if ai < len(s.shared) else ("simple", ai)
            if ai == 20: return False
            if ai == 21: return True
            if ai in (22, 23): return None
            if ai == 25: v = struct.unpack(">e", s.b[s.i:s.i + 2])[0]; s.i += 2; return v
            if ai == 26: v = struct.unpack(">f", s.b[s.i:s.i + 4])[0]; s.i += 4; return v
            if ai == 27: v = struct.unpack(">d", s.b[s.i:s.i + 8])[0]; s.i += 8; return v
        raise ValueError("bad byte %x at %d" % (ib, s.i))

def walk(v, out):
    if isinstance(v, dict):
        if "type" in v and "spawns" in v and isinstance(v["spawns"], list):
            m = out.setdefault(str(v["type"]), {}); mp = str(v.get("mapName") or "?")
            m[mp] = m.get(mp, 0) + len(v["spawns"])
        for x in v.values(): walk(x, out)
    elif isinstance(v, list):
        for x in v: walk(x, out)

if __name__ == "__main__":
    out = {}
    for f in glob.glob(os.path.join(sys.argv[1], "*.raw")):
        d = D(open(f, "rb").read()); before = {k: dict(v) for k, v in out.items()}
        walk(d.item(), out)
        mp = os.path.basename(f).split(".")[0]  # the file is one map; name it by the file
        for k, v in out.items():
            for m in list(v):
                if m not in (before.get(k) or {}) or v[m] != before[k].get(m):
                    c = v.pop(m) - (before.get(k) or {}).get(m, 0)
                    if m in (before.get(k) or {}): v[m] = before[k][m]
                    v[mp] = v.get(mp, 0) + c
    json.dump(out, sys.stdout, indent=0)
