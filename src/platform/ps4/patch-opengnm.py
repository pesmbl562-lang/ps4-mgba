#!/usr/bin/env python3
"""Apply OpenOrbis function-pointer compatibility adjustments to OpenGNM."""
from pathlib import Path

source_path = Path("/opt/opengnm/src/driver_orbis.c")
if not source_path.is_file():
    raise SystemExit(f"OpenGNM source not found: {source_path}")

source = source_path.read_text()

old_module_list = "int result = sceKernelGetModuleList(\n\t    modules, uasize(modules), &available\n\t);"
new_module_list = "int result = ((int(*)(OrbisKernelModule*, size_t, size_t*))sceKernelGetModuleList)(modules, uasize(modules), &available);"
old_module_info = "if (sceKernelGetModuleInfo(modules[i], &info) != 0) {"
new_module_info = "if (((int(*)(OrbisKernelModule, OrbisKernelModuleInfo*))sceKernelGetModuleInfo)(modules[i], &info) != 0) {"

count_list = source.count(old_module_list)
count_info = source.count(old_module_info)
if count_list != 2 or count_info != 2:
    raise SystemExit(
        f"Unexpected OpenGNM source layout: GetModuleList={count_list}, "
        f"GetModuleInfo={count_info}; expected two of each"
    )

source = source.replace(old_module_list, new_module_list)
source = source.replace(old_module_info, new_module_info)
source_path.write_text(source)
print("Patched both OpenGNM Orbis kernel-query call sites.")
