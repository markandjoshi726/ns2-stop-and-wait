"""Verify classic NS2 wired traces against the assignment's Figure 8."""
from decimal import Decimal
from pathlib import Path
import argparse

# TCP and ACK receive times, in units of 0.1 ms, transcribed from Figure 8.
REFERENCE = [(3016, 5032), (7448, 9464), (11880, 13896), (16312, 18328),
             (20744, 22760), (25176, 27192), (29608, 31624)]


def check(path):
    events = []
    for line_no, line in enumerate(path.read_text().splitlines(), 1):
        f = line.split()
        if not f or f[0] == "v":
            continue
        if len(f) != 12 or f[0] not in ("+", "-", "r"):
            raise ValueError(f"line {line_no}: drop or unexpected event")
        events.append((f[0], Decimal(f[1]) * 10000, f[2], f[3], f[4],
                       int(f[5]), int(f[10]), int(f[11])))
    if len(events) != 6 * len(REFERENCE):
        raise ValueError(f"expected 42 events, found {len(events)}")

    rows = []
    start = 1000
    for seq, (received, ack) in enumerate(REFERENCE):
        for offset, (kind, src, dst, size, sent, end) in enumerate([
            ("tcp", "0", "1", 1040 if seq else 40, start, received),
            ("ack", "1", "0", 40, received, ack),
        ]):
            i = seq * 6 + offset * 3
            uid = events[i][-1]
            for j, (action, time) in enumerate([("+", sent), ("-", sent), ("r", end)]):
                expected = (action, time, src, dst, kind, size, seq, uid)
                if events[i+j] != expected:
                    raise ValueError(f"event {i+j+1}: expected {expected}, got {events[i+j]}")
        rows.append(tuple(int(events[seq*6+j][1]) for j in (1, 2, 5)))
        start = ack
    return rows


def diagram(rows, path):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 310" font-family="DejaVu Sans, sans-serif">',
             '<title>Seven successive TCP and ACK exchanges on a one-packet window</title>',
             '<rect width="980" height="310" rx="16" fill="#101d32"/>']

    def label(x, y, value, size=15, color="#eaf3ff", anchor="middle"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{value}</text>')

    def x(t):
        return 120 + t * 0.026

    label(26, 38, "TCP window = 1", 22, anchor="start")
    label(940, 38, "TCP  ↘", 16, "#68ddfb", "end")
    label(830, 38, "ACK  ↗", 16, "#ffbd68", "end")
    for name, y in (("Sender", 105), ("Receiver", 210)):
        label(20, y+5, name, anchor="start")
        parts.append(f'<path d="M120 {y} H953" stroke="#7186a4"/>')
    for i, (start, receive, ack) in enumerate(rows):
        a, b, c = x(start), x(receive), x(ack)
        label(a, 83, f"{start/10000:.4f}", 13)
        label(b, 236, f"Seq {i}", 14)
        for left, top, right, bottom, color in [(a,105,b,210,"#68ddfb"), (b,210,c,105,"#ffbd68")]:
            parts.append(f'<path d="M{left} {top} L{right} {bottom}" stroke="{color}" stroke-width="3"/>')
            parts.append(f'<circle cx="{right}" cy="{bottom}" r="4" fill="{color}"/>')
    label(c, 83, f"{ack/10000:.4f}", 13)
    label(490, 283, "Simulation time (s)     →     Each ACK arrival releases the next packet.", 16, "#c2cfdf")
    path.write_text("\n".join(parts + ["</svg>"]) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    rows = check(args.trace)
    for i, (start, rx, ack) in enumerate(rows):
        print(f"{i}: send {start/10000:.4f} s, receive {rx/10000:.4f} s, "
              f"ACK {ack/10000:.4f} s, RTT {(ack-start)/10:.1f} ms")
    if args.svg:
        diagram(rows, args.svg)
    print("PASS: 7 exchanges match Figure 8.")
