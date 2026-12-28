#!/usr/bin/env python3
"""Create tiny, deterministic PCAP fixtures entirely offline.

No sockets, raw interfaces, live requests, or network transmission. Addresses
are reserved for documentation. Frames contain TCP headers and no payload.
"""
from pathlib import Path
import ipaddress
import struct

DATA = Path(__file__).resolve().parents[1] / "data"
SERVER = "192.0.2.80"
EPOCH = 1767225600  # fixed synthetic timestamp, not actual incident date

def checksum(data):
    if len(data) % 2:
        data += b"\0"
    words = struct.unpack(f"!{len(data)//2}H", data)
    total = sum(words)
    while total >> 16:
        total = (total & 0xffff) + (total >> 16)
    return (~total) & 0xffff

def frame(src, dst, sport, dport, seq, ack, flags, ident):
    src_bytes = ipaddress.IPv4Address(src).packed
    dst_bytes = ipaddress.IPv4Address(dst).packed
    tcp = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, 0x50, flags, 4096, 0, 0)
    pseudo = src_bytes + dst_bytes + struct.pack("!BBH", 0, 6, len(tcp))
    tc = checksum(pseudo + tcp)
    tcp = tcp[:16] + struct.pack("!H", tc) + tcp[18:]
    ip = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 40, ident % 65536, 0, 64, 6, 0, src_bytes, dst_bytes)
    ip = ip[:10] + struct.pack("!H", checksum(ip)) + ip[12:]
    # Locally administered fictional Ethernet addresses.
    client_mac = bytes.fromhex("020000000001")
    server_mac = bytes.fromhex("020000000080")
    eth = (server_mac + client_mac if dst == SERVER else client_mac + server_mac) + bytes.fromhex("0800")
    return eth + ip + tcp

def write_pcap(path, rows):
    with path.open("wb") as f:
        f.write(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
        for ident, (offset_us, src, dst, sp, dp, seq, ack, flags) in enumerate(sorted(rows), 1):
            packet = frame(src, dst, sp, dp, seq, ack, flags, ident)
            sec, usec = divmod(offset_us, 1_000_000)
            f.write(struct.pack("<IIII", EPOCH + sec, usec, len(packet), len(packet)))
            f.write(packet)

def fixture(path, attempts, completes):
    rows = []
    for i in range(attempts):
        # Fixed 60-second study interval; unique illustrative connections.
        t = 500_000 + (i * 58_000_000 // attempts)
        c = f"198.51.100.{1 + i % 12}"
        cp, cs, ss = 41000+i, 10000+100*i, 50000+100*i
        rows.append((t, c, SERVER, cp, 443, cs, 0, 0x02))
        rows.append((t+12_000, SERVER, c, 443, cp, ss, cs+1, 0x12))
        if i < completes:
            rows.append((t+25_000, c, SERVER, cp, 443, cs+1, ss+1, 0x10))
        # Include occasional duplicate SYN-ACKs on incomplete connections
        # to test deduplication without treating packet count as flow count.
        elif i % 7 == 0:
            rows.append((t+90_000, SERVER, c, 443, cp, ss, cs+1, 0x12))
    write_pcap(path, rows)

if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    fixture(DATA/"baseline.pcap", 24, 23)
    fixture(DATA/"degraded.pcap", 96, 16)
    print("Created offline PCAP fixtures: baseline.pcap, degraded.pcap")
