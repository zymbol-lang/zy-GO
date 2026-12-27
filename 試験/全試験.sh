#!/usr/bin/env bash
# ============================================================
# 試験/全試験.sh — run every 囲碁 test suite
#   bash 試験/全試験.sh
# ============================================================
#
# ── NOTE ─────────────────────────────────────────────────────────────────
# This script is not the authority. It used to decide correctness by
# grepping the suite's output for FAIL, so a suite that crashed half way
# through printed no FAIL and passed — measured, not supposed. Since
# 2026-09-29 each suite ends a failing run with `<~ 1` (IDEA-GOL-012), and
# a crash exits non-zero anyway, so this reads the exit status instead. It
# runs both Rust engines, each named by its flag: since Zymbol v0.0.11 a bare
# `zymbol run` is the VM, and before it was the tree-walker.
#
# The gate is in ZyQuality, which compares each suite against a golden (a
# truncated run does not match one) and runs every engine that can:
#
#     cd ../zyquality && ./zyq suite --only project
#     cd ../zyquality && bash project/run.sh --only go
#
# What is still worth running here is the `zymbol check` sweep below, which
# is about this application's own sources.
# ─────────────────────────────────────────────────────────────────────────
set -u
cd "$(dirname "$0")/.."

fallo=0
for motor in --tw --vm; do
for suite in 試験/文字試験.zy 試験/言語検証.zy 試験/api試験.zy 試験/盤試験.zy 試験/計算試験.zy 試験/思考試験.zy 試験/描画試験.zy 試験/棋譜試験.zy 試験/通信試験.zy; do
    echo "─── $motor $suite"
    salida=$(zymbol run "$motor" "$suite" 2>&1)
    estado=$?
    echo "$salida" | tail -1
    if [ "$estado" -ne 0 ]; then
        echo "$salida"
        fallo=1
    fi
    echo
done
done

echo "─── 試験/通信対局試験.py"
salida=$(python3 試験/通信対局試験.py 2>&1)
estado=$?
echo "$salida" | tail -1
if [ "$estado" -ne 0 ]; then
    echo "$salida"
    fallo=1
fi
echo

if [ "$fallo" -eq 0 ]; then
    echo "全試験 PASS"
else
    echo "全試験 FAIL"
    exit 1
fi
