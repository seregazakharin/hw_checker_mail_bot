import math


class SegmentTree:
    def __init__(self, sequence, op):
        items = list(sequence)
        self.size = len(items)
        self.tree = [None] * (4 * len(items))
        self.op = op

        def build(i, a, b):
            if a == b:
                self.tree[i] = items[a]
            else:
                m = (a + b) // 2
                i1 = 2 * i + 1
                i2 = 2 * i + 2
                build(i1, a, m)
                build(i2, m + 1, b)
                self.tree[i] = self.op(self.tree[i1], self.tree[i2])

        build(0, 0, self.size - 1)

    def query(self, l, r):
        def query(l, r, i, a, b):
            if l == a and r == b:
                return self.tree[i]
            else:
                m = (a + b) // 2
                if r <= m:
                    return query(l, r, 2 * i + 1, a,     m)
                elif l > m:
                    return query(l, r, 2 * i + 2, m + 1, b)
                else:
                    q1 = query(l,     m, 2 * i + 1, a,     m)
                    q2 = query(m + 1, r, 2 * i + 2, m + 1, b)
                    return self.op(q1, q2)

        return query(l, r, 0, 0, self.size - 1)

    def update(self, j, x):
        def update(i, a, b):
            if a == b:
                self.tree[i] = x
            else:
                m = (a + b) // 2
                i1 = 2 * i + 1
                i2 = 2 * i + 2
                if j <= m:
                    update(i1, a, m)
                else:
                    update(i2, m + 1, b)
                self.tree[i] = self.op(self.tree[i1], self.tree[i2])

        update(0, 0, self.size - 1)


class FenwickTree:
    def __init__(self, sequence, zero, plus, minus):
        self.zero = zero
        self.plus = plus
        self.minus = minus

        v = list(sequence)
        self.size = len(v)
        self.tree = [None] * self.size

        def build(l, r):
            sum = self.zero
            bound = min(r, self.size)
            while l < bound:
                m = (l + r) // 2
                sum = self.plus(sum, build(l, m))
                l = m + 1
            if r < self.size:
                sum = self.plus(sum, v[r])
                self.tree[r] = sum
            return sum

        r = 1
        while r < self.size:
            r *= 2

        build(0, r - 1)

    def query(self, l, r):
        def query(i):
            v = self.zero
            while i >= 0:
                v = self.plus(v, self.tree[i])
                i = (i & (i + 1)) - 1
            return v

        return self.minus(query(r), query(l - 1))

    def update(self, i, delta):
        while i < self.size:
            self.tree[i] = self.plus(self.tree[i], delta)
            i = i | (i + 1)


log2 = lambda x: 0 if x == 0 else int(math.log2(x))


class SparseTable:
    def __init__(self, sequence, op):
        self.op = op

        v = list(sequence)
        n = len(v)
        m = log2(n) + 1

        self.st = []

        self.st.append(v)

        for j in range(1, m):
            power = 2**(j - 1)
            prev = self.st[-1]
            col = list(map(self.op, prev, prev[power:]))
            self.st.append(col)
        self.m = m

    def query(self, l, r):
        j = log2(r - l + 1)
        return self.op(self.st[j][l], self.st[j][r - 2**j + 1])
