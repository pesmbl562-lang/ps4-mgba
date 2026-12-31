#!/usr/bin/env python3
"""Apply the OpenOrbis function-pointer compatibility adjustments to OpenGNM."""
from pathlib import Path
import re
import sys

source_path = Path("/opt/opengnm/src/driver_orbis.c")
if not source_path.is_file():
    raise SystemExit(f"OpenGNM source not found: {source_path}")

source = source_path.read_text()
start = source.find("static void* resolvegnmdriversym")
if start < 0:
    raise SystemExit("resolvegnmdriversym() was not found in OpenGNM")
end = source.find("\n#else", start)
if end < 0:
    raise SystemExit("Could not locate the end of the Orbis implementation")
prefix, target, suffix = source[:start], source[start:end], source[end:]

changes = [
    (
        r"int result = sceKernelGetModuleList\(\s*modules,\s*uasize\(modules\),\s*&available\s*\);",
        "int result = ((int(*)(OrbisKernelModule*, size_t, size_t*))\n\t    sceKernelGetModuleList)(modules, uasize(modules), &available);",
        "sceKernelGetModuleList",
    ),
    (
        r"if \(sceKernelGetModuleInfo\(modules\[i\], &info\) != 0\) \{",
        "if (((int(*)(OrbisKernelModule, OrbisKernelModuleInfo*))\n\t\t    sceKernelGetModuleInfo)(modules[i], &info) != 0) {",
        "sceKernelGetModuleInfo",
    ),
]

for pattern, replacement, label in changes:
    target, count = re.subn(pattern, lambda _match: replacement, target, count=1)
    if count != 1:
        raise SystemExit(f"Expected exactly one {label} declaration in target function; found {count}")

source_path.write_text(prefix + target + suffix)
print("Applied OpenGNM Orbis compatibility adjustments.")
