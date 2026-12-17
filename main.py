import os
import sys


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"

    names = sorted(n for n in os.listdir(indir) if n.endswith(".in"))
    inname = names[0]
    stem = inname[:-3]
    with open(os.path.join(indir, inname), "rb") as f:
        it = iter(map(int, f.read().split()))

    T = next(it)
    chunks = []

    for _ in range(T):
        N = next(it)
        K = next(it)
        n2 = N * N
        full = (1 << N) - 1

        dom = [full] * n2
        for i in range(n2):
            v = next(it)
            if v:
                dom[i] = 1 << (v - 1)

        ineq = [[] for _ in range(n2)]
        for _ in range(K):
            r1 = next(it)
            c1 = next(it)
            r2 = next(it)
            c2 = next(it)
            a = r1 * N + c1
            b = r2 * N + c2
            ineq[a].append((b, 1))
            ineq[b].append((a, 0))

        rows = [[r * N + c for c in range(N)] for r in range(N)]
        cols = [[r * N + c for r in range(N)] for c in range(N)]
        peers = []
        degs = [0] * n2
        for i in range(n2):
            p = [x for x in rows[i // N] + cols[i % N] if x != i]
            peers.append(p)
            degs[i] = len(p) + len(ineq[i])

        below = [(1 << v) - 1 for v in range(N)]
        above = [full ^ ((1 << (v + 1)) - 1) for v in range(N)]

        def propagate(dom, queue):
            while queue:
                i = queue.pop()
                di = dom[i]
                if not di:
                    return False
                if (di & (di - 1)) == 0:
                    for j in peers[i]:
                        dj = dom[j]
                        if dj & di:
                            nd = dj & ~di
                            if not nd:
                                return False
                            dom[j] = nd
                            queue.append(j)
                for j, less in ineq[i]:
                    if less:
                        a = i
                        b = j
                    else:
                        a = j
                        b = i
                    A = dom[a]
                    B = dom[b]
                    nA = A & below[B.bit_length() - 1]
                    if nA != A:
                        if not nA:
                            return False
                        dom[a] = nA
                        queue.append(a)
                    lb = (nA & -nA).bit_length() - 1
                    nB = B & above[lb]
                    if nB != B:
                        if not nB:
                            return False
                        dom[b] = nB
                        queue.append(b)
            return True

        def hidden(dom):
            for r in range(N):
                base = r * N
                for v in range(N):
                    bit = 1 << v
                    cand = -1
                    for c in range(N):
                        i = base + c
                        if dom[i] & bit:
                            if cand >= 0:
                                cand = -2
                                break
                            cand = i
                    if cand == -2:
                        continue
                    if cand < 0:
                        return -1, 0
                    if dom[cand] != bit:
                        return cand, bit
            for c in range(N):
                for v in range(N):
                    bit = 1 << v
                    cand = -1
                    for r in range(N):
                        i = r * N + c
                        if dom[i] & bit:
                            if cand >= 0:
                                cand = -2
                                break
                            cand = i
                    if cand == -2:
                        continue
                    if cand < 0:
                        return -1, 0
                    if dom[cand] != bit:
                        return cand, bit
            return None, None

        def search(dom):
            while True:
                cell, bit = hidden(dom)
                if cell is None:
                    break
                if cell < 0:
                    return None
                dom[cell] = bit
                if not propagate(dom, [cell]):
                    return None

            best = -1
            bestcnt = N + 1
            bestdeg = -1
            for i in range(n2):
                d = dom[i]
                cnt = d.bit_count()
                if cnt > 1 and (cnt < bestcnt or (cnt == bestcnt and degs[i] > bestdeg)):
                    best = i
                    bestcnt = cnt
                    bestdeg = degs[i]
            if best < 0:
                return dom

            bits = dom[best]
            while bits:
                bit = bits & -bits
                bits -= bit
                nd = dom.copy()
                nd[best] = bit
                if propagate(nd, [best]):
                    res = search(nd)
                    if res is not None:
                        return res
            return None

        if not propagate(dom, list(range(n2))):
            sol = None
        else:
            sol = search(dom)
        if sol is None:
            sol = dom

        chunks.append("\n".join(str(sol[i].bit_length()) for i in range(n2)))

    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, stem + ".out"), "w") as f:
        f.write("\n".join(chunks))
        f.write("\n")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
