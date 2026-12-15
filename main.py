import os
from _json import make_scanner


class _Ctx:
    # Minimal context the C JSON scanner reads; importing json itself
    # costs several ms of startup, _json alone is nearly free.
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = float
    memo = {}
    strict = True


_scan = make_scanner(_Ctx())
_table = bytes.maketrans(b" \n", b",,")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(in_dir + "/" + name, "rb") as f:
        data = f.read()

    # Input is plain decimal ints separated by single spaces and LFs.
    # Turning separators into commas lets the C JSON scanner parse the
    # whole file as one list of exact ints (weights reach 2^62, the
    # answer passes 2^63, so float parsing would corrupt both).
    try:
        a = _scan("[" + data.translate(_table).rstrip(b",").decode() + "]", 0)[0]
    except Exception:
        a = list(map(int, data.split()))
    n = a[0]
    m = a[1]

    if n == 1:
        ans = 0
    elif m < n - 1:
        ans = -1
    else:
        ws = a[4::3]
        us = a[2::3]
        vs = a[3::3]
        # Sorting edge indices by weight through a C getitem key beats
        # building/sorting packed ints or (w, u, v) tuples, and equal
        # weights (common here) stay cheap. Kruskal then walks the
        # order once, stopping as soon as the tree is complete.
        order = sorted(range(m), key=ws.__getitem__)
        parent = list(range(n))
        size = [1] * n
        total = 0
        taken = 0
        need = n - 1
        for i in order:
            u = us[i]
            v = vs[i]
            pu = parent[u]
            pv = parent[v]
            # Same parent (a loop edge included) means same component:
            # reject without walking either find chain.
            if pu == pv:
                continue
            ru = u
            while pu != ru:
                parent[ru] = parent[pu]
                ru = pu
                pu = parent[ru]
            rv = v
            while pv != rv:
                parent[rv] = parent[pv]
                rv = pv
                pv = parent[rv]
            if ru != rv:
                # Cache both component sizes: the compare and the
                # union update would otherwise index size[] twice each.
                sru = size[ru]
                srv = size[rv]
                if sru < srv:
                    ru, rv = rv, ru
                    sru, srv = srv, sru
                parent[rv] = ru
                size[ru] = sru + srv
                total += ws[i]
                taken += 1
                if taken == need:
                    break
        ans = total if taken == need else -1

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(out_dir + "/" + out_name, "w") as f:
        f.write(str(ans) + "\n")


main()
