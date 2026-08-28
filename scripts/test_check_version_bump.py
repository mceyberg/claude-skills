#!/usr/bin/env python3
"""Run: python3 scripts/test_check_version_bump.py"""
from check_version_bump import valid_step, parse

# canonical single steps
assert valid_step((1, 0, 0), (1, 0, 1))   # patch
assert valid_step((1, 0, 1), (1, 1, 0))   # minor resets patch
assert valid_step((1, 1, 0), (2, 0, 0))   # major resets minor+patch

# not single steps
assert not valid_step((1, 0, 0), (1, 0, 2))    # skipped a patch
assert not valid_step((1, 0, 1), (1, 1, 1))    # minor without patch reset
assert not valid_step((1, 1, 0), (2, 1, 0))    # major without reset
assert not valid_step((1, 0, 0), (1, 0, 0))    # no change
assert not valid_step((1, 2, 0), (1, 1, 0))    # backwards

assert parse("0.1.0", "x") == (0, 1, 0)

print("ok")
