#!/usr/bin/env python3
"""Report detected tools and PDK without installing or replacing anything."""
import importlib
import os
from project import executable, pdk_root

for name in ("yosys", "ngspice", "xschem", "iverilog", "vvp", "python3"):
    try:
        print(f"{name}: {executable(name)}")
    except SystemExit as e:
        print(e)
try:
    print("PDK_ROOT:", pdk_root())
except SystemExit as e:
    print(e)
for name in ("numpy", "matplotlib", "yaml", "cocotb"):
    try:
        module = importlib.import_module(name)
        print(name, getattr(module, "__version__", "installed"))
    except ImportError:
        print(f"{name}: missing; install tools/requirements.txt in a user venv")
