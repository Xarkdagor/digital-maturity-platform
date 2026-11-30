"""Indian-style number formatting (lakh and crore)."""


def inr(value: float) -> str:
    """Format as Indian rupees with lakh/crore grouping, e.g. 1234567 -> Rs 12,34,567."""
    sign = "-" if value < 0 else ""
    n = int(round(abs(value)))
    s = str(n)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}\u20b9{s}"


def inr_short(value: float) -> str:
    """Compact form for headline numbers: Rs 2.50 Cr, Rs 12.4 L, Rs 8,500."""
    sign = "-" if value < 0 else ""
    v = abs(value)
    if v >= 1e7:
        return f"{sign}\u20b9{v / 1e7:.2f} Cr"
    if v >= 1e5:
        return f"{sign}\u20b9{v / 1e5:.1f} L"
    return inr(value)
