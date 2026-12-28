#!/usr/bin/env bash
# Builds the firmware for a PC and runs it against a simulated machine.
# 0 = normal run, 1 and 2 = faults that the firmware must catch.
set -e
cd "$(dirname "$0")/.."
g++ -std=c++17 -O2 -Isim sim/sim.cpp -o /tmp/orbit-sim
for s in 0 1 2; do echo "== scenario $s"; /tmp/orbit-sim $s; done
