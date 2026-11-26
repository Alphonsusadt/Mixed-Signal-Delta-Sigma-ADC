#!/bin/bash
# Build a shared library for the ngspice XSPICE d_cosim model from Verilog, with Verilator.
#
# Same steps as ngspice's own script share/ngspice/scripts/vlnggen, done in bash because the
# vlnggen shipped with ngspice-46 in IIC-OSIC-TOOLS fails with Verilator 5.046: the ngspice
# interpreter lower-cases its 'shell' lines, so the option -Mdir reaches Verilator as -mdir.
# (The Icarus route, ivlng.so, is not usable either: that build does not export Cosim_setup.)
#
# Usage: build_cosim_so.sh <name> <verilog files and Verilator options...>
# Output: <name>.so in the current directory, for  .model x d_cosim simulation="./<name>.so"
# Port order seen by d_cosim: inputs, then outputs, in the order Verilator lists them.
set -e
NAME=$1; shift
NG=$(dirname "$(dirname "$(readlink -f "$(command -v ngspice)")")")
SRC=$NG/share/ngspice/scripts/src
OBJ=${NAME}_obj_dir
[ -f "$SRC/verilator_shim.cpp" ] || { echo "ngspice shim sources not found in $SRC"; exit 1; }
rm -rf "$OBJ"
verilator -Mdir "$OBJ" --prefix Vlng --CFLAGS -fpic --cc "$@"
# port lists for the shim, generated from Vlng.h exactly as vlnggen does
python3 - "$OBJ" <<'EOF'
import sys, os
obj = sys.argv[1]
files = {t: open(os.path.join(obj, f + ".h"), "w") for t, f in
         (("VL_INOUT", "inouts"), ("VL_IN", "inputs"), ("VL_OUT", "outputs"))}
for f in files.values():
    f.write("/* Generated code: do not edit. */\n")
for line in open(os.path.join(obj, "Vlng.h")):
    end = line.find(")")
    if end < 0:
        continue
    line = line[:end + 1]
    for tag in ("VL_INOUT", "VL_IN", "VL_OUT"):
        o = line.find(tag)
        if o >= 0:
            rest = line[o + len(tag):]
            p = rest.find("(")
            files[tag].write(f"VL_DATA({rest[:p]},{rest[p + 2:]}\n")
            break
for f in files.values():
    f.close()
EOF
verilator -Mdir "$OBJ" --prefix Vlng --CFLAGS -I"$SRC" --CFLAGS -fpic --cc --build --exe \
    "$SRC/verilator_main.cpp" "$SRC/verilator_shim.cpp" "$@" > "$OBJ/build.log" 2>&1 \
    || { tail -20 "$OBJ/build.log"; exit 1; }
OBJS="$OBJ/verilator_shim.o $OBJ/verilated.o $OBJ/verilated_threads.o"
g++ --shared $OBJS "$OBJ/Vlng__ALL.a" -pthread -lpthread -o "$NAME.so"
echo "built $NAME.so"; cat "$OBJ/inputs.h" "$OBJ/outputs.h" | grep VL_DATA
