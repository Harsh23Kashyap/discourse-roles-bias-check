"""Clean rerun driver: runs the sealed runner unchanged, with its seal check and overwrite refusal, into a new directory."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import run_extension as rx  # noqa: E402

out = os.path.join(PKG, sys.argv[1] if len(sys.argv) > 1 else "results/rerun-1")
sealed_guard = rx.guard
rx.OUT = out
rx.guard = lambda: sealed_guard(out=out)
rx.main()
