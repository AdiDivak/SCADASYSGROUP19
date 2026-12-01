#switch this to "real" for on campus setup
MODE = "sim"

ENCLAVES = {
    "sim": {
        "enclave1": ("127.0.0.1", 5021),
        "enclave2": ("127.0.0.1", 5022),
        "enclave3": ("127.0.0.1", 5023),
        "enclave4": ("127.0.0.1", 5024),
    },
    "real": {
        "enclave1": ("192.168.1.11", 502),
        "enclave2": ("192.168.1.12", 502),
        "enclave3": ("192.168.1.13", 502),
        "enclave4": ("192.168.1.14", 502),
    },
}

# 0-based pymodbus addresses (CCW 00001 -> 0). Update to match your CCW Modbus mapping.
COIL_START = 0
COIL_STOP = 1
COIL_LIGHT = 2

POLL_SECONDS = 2
