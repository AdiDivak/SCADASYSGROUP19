"""This is a fake Modbus TCP PLC using only the standard library (threads).
HOW TO USE: go in terminal and run, "python fake_plc.py [put port]"
ex. python fake_plc.py 5021 OR python fake_plc.py 5024
open 4 fake PLC in background (run 5021,22,23, and 24) and run supervisory.py, 
then run "supervisory.py start enclave1"
MAKE SURE: MODE = "sim" in config.py
The supports function codes 1, 2, 3, 4, 5, 6, 15, 16. All addresses are 0-based.
"""
from os import path #gtemporarily 
import socket
import struct
import sys
import threading
import time

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5020
COIL_START, COIL_STOP, COIL_LIGHT = 0, 1, 2
SIZE = 100
lock = threading.Lock()
coils = [0] * SIZE
discrete = [0] * SIZE
holding = [0] * SIZE
inputs = [0] * SIZE

def recv_exact(conn, n):
    data = b""
    while len(data) < n:
        chunk = conn.recv(n - len(data))
        if not chunk:
            raise ConnectionError("closed")
        data += chunk
    return data

def pack_bits(bits):
    out = bytearray((len(bits) + 7) // 8)
    for i, b in enumerate(bits):
        if b:
            out[i // 8] |= 1 << (i % 8) #the first coil = lowest bit
    return bytes(out)

def handle_pdu(pdu):
    fc = pdu[0]
    err = lambda code: bytes([fc | 0x80, code]) #if 1=bad function, 2=bad address, 3=bad value
    try:
        with lock:
            if fc in (1, 2):
                addr, count = struct.unpack(">HH", pdu[1:5])
                table = coils if fc == 1 else discrete
                if not (1 <= count <= 2000) or addr + count > SIZE:
                    return err(2)
                data = pack_bits(table[addr:addr + count])
                return bytes([fc, len(data)]) + data
            if fc in (3, 4):
                addr, count = struct.unpack(">HH", pdu[1:5])
                table = holding if fc == 3 else inputs
                if not (1 <= count <= 125) or addr + count > SIZE:
                    return err(2)
                return bytes([fc, count * 2]) + struct.pack(f">{count}H", *table[addr:addr + count])
            if fc == 5:
                addr, val = struct.unpack(">HH", pdu[1:5])
                if addr >= SIZE:
                    return err(2)
                if val not in (0x0000, 0xFF00):
                    return err(3)
                coils[addr] = 1 if val else 0
                return pdu[:5]
            if fc == 6:
                addr, val = struct.unpack(">HH", pdu[1:5])
                if addr >= SIZE:
                    return err(2)
                holding[addr] = val
                return pdu[:5]
            if fc == 15:
                addr, count, nbytes = struct.unpack(">HHB", pdu[1:6])
                if not (1 <= count <= 1968) or addr + count > SIZE:
                    return err(2)
                data = pdu[6:6 + nbytes]
                for i in range(count):
                    coils[addr + i] = (data[i // 8] >> (i % 8)) & 1
                return pdu[:5]
            if fc == 16:
                addr, count, nbytes = struct.unpack(">HHB", pdu[1:6])
                if not (1 <= count <= 123) or addr + count > SIZE:
                    return err(2)
                vals = struct.unpack(f">{count}H", pdu[6:6 + count * 2])
                holding[addr:addr + count] = vals
                return pdu[:5]
    except (struct.error, IndexError):
        return err(3)
    return err(1)

def serve_client(conn, addr):
    print(f"client connected: {addr[0]}:{addr[1]}")
    try:
        while True:
            tid, _pid, length, unit = struct.unpack(">HHHB", recv_exact(conn, 7))
            pdu = recv_exact(conn, length - 1)
            resp = handle_pdu(pdu)
            conn.sendall(struct.pack(">HHHB", tid, 0, len(resp) + 1, unit) + resp)
    except (ConnectionError, OSError, struct.error):
        pass
    finally:
        conn.close()
        print(f"client disconnected: {addr[0]}:{addr[1]}")

def plc_logic():
    """light = (Start OR light) AND NOT Stop"""
    last = None
    while True:
        with lock:
            coils[COIL_LIGHT] = int((coils[COIL_START] or coils[COIL_LIGHT]) and not coils[COIL_STOP])
            state = (coils[COIL_START], coils[COIL_STOP], coils[COIL_LIGHT])
        if state != last:
            print(f"[{time.strftime('%H:%M:%S')}] start={state[0]} stop={state[1]} light={state[2]}")
            last = state
        time.sleep(0.1)

def main():
    threading.Thread(target=plc_logic, daemon=True).start()
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", PORT))
    srv.listen(5)
    print(f"Fake PLC listening on 0.0.0.0:{PORT}. Ctrl+C to stop.")
    try:
        while True:
            conn, addr = srv.accept()
            threading.Thread(target=serve_client, args=(conn, addr), daemon=True).start()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        srv.close()


if __name__ == "__main__":
    main()
