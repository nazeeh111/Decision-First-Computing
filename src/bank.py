"""Read a finite, exact winner specification. No synthesizer dependencies."""
from dataclasses import dataclass
from pathlib import Path
import json


def width(maxval):
    return max(1, maxval.bit_length())


@dataclass(frozen=True)
class Bank:
    masks: tuple[int, ...]
    n: int
    b: int

    @classmethod
    def read(cls, path, bits=None):
        spec = json.loads(Path(path).read_text())
        if set(spec) != {"objective", "tie", "rows", "bits"} or (
                spec["objective"], spec["tie"]) != ("argmax_bipolar", "lowest_index"):
            raise ValueError("expected argmax_bipolar, lowest_index, bits and rows")
        rows = spec["rows"]
        b = spec["bits"] if bits is None else bits
        if type(b) is not int or not 2 <= b <= 32:
            raise ValueError("signed width must be 2..32")
        if not isinstance(rows, list) or not 2 <= len(rows) <= 64:
            raise ValueError("need 2..64 masks")
        if not all(isinstance(r, str) and 1 <= len(r) <= 256 and set(r) <= set("01") for r in rows):
            raise ValueError("rows must be binary strings (1..256 columns)")
        if len(set(rows)) != len(rows) or len({(len(r),r.count("1")) for r in rows}) != 1:
            raise ValueError("need distinct masks of identical length and weight")
        # Text is chip 0 first, HDL signal word[0] is chip 0.
        return cls(tuple(int(s[::-1], 2) for s in rows), len(rows[0]), b)

    @property
    def k(self):
        return len(self.masks)

    @property
    def ia(self):
        return width(self.k-1)

    @property
    def pa(self):
        return width(self.b-1)

    @property
    def active(self):
        # Coordinates present in every row or none can be erased before counting.
        bits = 0
        for m in self.masks:
            bits |= m ^ self.masks[0]
        return bits

    @property
    def pos(self):
        return tuple(m & self.active for m in self.masks)

    @property
    def w(self):
        return self.pos[0].bit_count()

    @property
    def dist(self):
        return [[(i & ~j).bit_count() for j in self.masks] for i in self.masks]

    @property
    def radius(self):
        return max(map(max, self.dist))

    @property
    def cw(self):
        return width(self.w)

    @property
    def full(self):
        return width(self.w * ((1 << self.b)-1))

    def choose(self, state_bits=None):
        """Largest dyadic bucket at the requested state width.

        A live residual spans 0..H+Q-2 and all ones is reserved for dead.
        Q <= 2**S-H minimizes the number of occupancy detectors in this family.
        """
        s=self.radius.bit_length() if state_bits is None else state_bits
        if type(s) is not int or not 1<=s<=16 or (1<<s)<=self.radius:
            raise ValueError('state budget cannot encode this bank and the dead marker')
        return min(64,1<<(((1<<s)-self.radius).bit_length()-1))

    def parameters(self, q):
        if q < 1 or (q & (q-1)) or q > 64:
            raise ValueError("bucket size must be a power of two up to 64")
        # z <= 2*dead + w, and min(z) <= 2*(q-1) + w.
        limit = self.radius + q - 1
        state = width(limit)  # all ones is always reserved for dead
        dead = (1 << state) - 1
        return dict(n=self.n, bits=self.b, k=self.k, weight=self.w,
                    active=hex(self.active), radius=self.radius, full_width=self.full,
                    q=q, limit=limit, state=state, dead=dead,
                    raw=width(2*dead+self.w), buckets=(2*(q-1)+self.w)//q + 1)

    def planes(self, x):
        if len(x) != self.n or any(v < -(1 << (self.b-1)) or v >= 1 << (self.b-1) for v in x):
            raise ValueError("out of range sample")
        return [sum(((a >> j) & 1) << i for i,a in enumerate(x))
                for j in range(self.b-1,-1,-1)]

    def scores(self, x):
        return [sum(t if m >> i & 1 else -t for i,t in enumerate(x)) for m in self.masks]


def exact_stop(p, dist, remaining):
    """Necessary and sufficient for the observed whole-plane prefix."""
    lead = min(range(len(p)), key=p.__getitem__)
    scale = 1 << remaining
    return all(scale*(v-p[lead]) >= dist[lead][i]*(scale-1) + (i < lead)
               for i,v in enumerate(p))
