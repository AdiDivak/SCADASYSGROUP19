"""How to usa:
python supervisor.py  ***poll all enclaves forever***
python supervisor.py start enclave1 ***press Start on one enclave***
python supervisor.py stop enclave1 ***press Stop on one enclave***
"""
from os import path #VScode use, temporarily 
import sys
import time
from pymodbus.client import ModbusTcpClient
import config

def connect(name):
    host, port = config.ENCLAVES[config.MODE][name]
    client = ModbusTcpClient(host, port=port, timeout=2)
    return client if client.connect() else None

def read_enclave(name):
    """Returns {'start':..,'stop':..,'light':..} or None if unreachable."""
    client = connect(name)
    if client is None:
        return None
    try:
        rr = client.read_coils(config.COIL_START, count=3)
        if rr.isError():
            return None
        start, stop, light = rr.bits[:3]
        return {"start": start, "stop": stop, "light": light}
    except Exception:
        return None
    finally:
        client.close()

def write_coil(name, address, value):
    client = connect(name)
    if client is None:
        return False
    try:
        return not client.write_coil(address, value).isError()
    except Exception:
        return False
    finally:
        client.close()

def press(name, coil):
    """Momentary button press: set the coil on, then off."""
    ok = write_coil(name, coil, True)
    time.sleep(0.3)
    write_coil(name, coil, False)
    return ok

def poll_forever():
    while True:
        print(time.strftime("%H:%M:%S"))
        for name in config.ENCLAVES[config.MODE]:
            state = read_enclave(name)
            print(f"  {name}: {state if state else 'UNREACHABLE'}")
        time.sleep(config.POLL_SECONDS)

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        try:
            poll_forever()
        except KeyboardInterrupt:
            print("\nStopped.")
    elif len(args) == 2 and args[0] in ("start", "stop") and args[1] in config.ENCLAVES[config.MODE]:
        coil = config.COIL_START if args[0] == "start" else config.COIL_STOP
        print("OK" if press(args[1], coil) else "FAILED")
    else:
        print(__doc__)
