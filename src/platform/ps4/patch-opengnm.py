#!/usr/bin/env python3
"""Apply OpenOrbis function-pointer compatibility adjustments to OpenGNM."""
from pathlib import Path
import re

source_path = Path("/opt/opengnm/src/driver_orbis.c")
if not source_path.is_file():
    raise SystemExit(f"OpenGNM source not found: {source_path}")

source = source_path.read_text()

changes = [
    (
        r"int result = sceKernelGetModuleList\\(\\s*modules,\\s*uasize\\(modules\\),\\s*&available\\s*\\);",
        "int result = ((int(*)(OrbisKernelModule*, size_t, size_t*))\\n\\t    sceKernelGetModuleList)(modules, uasize(modules), &available);",
        "sceKernelGetModuleList",
    ),
    (
        r"if \\(sceKernelGetModuleInfo\\(modules\\[i\\], &info\\) != 0\\) \\{",
        "if (((int(*)(OrbisKernelModule, OrbisKernelModuleInfo*))\\n\\t\\t    sceKernelGetModuleInfo)(modules[i], &info) != 0) {",
        "sceKernelGetModuleInfo",
    ),
]

for pattern, replacement, label in changes:
    source, count = re.subn(pattern, lambda _match: replacement, source)
    if count != 2:
        raise SystemExit(
            f"Expected exactly two {label} calls in OpenGNM Orbis source; found {count}"
        )

source_path.write_text(source)
print("Applied OpenGNM Orbis compatibility adjustments to both call sites.")
