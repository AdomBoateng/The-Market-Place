"""Quantum Marketplace application package."""

from __future__ import annotations

import os
import sys

_package_root = os.path.dirname(__file__)
if _package_root not in sys.path:
	sys.path.insert(0, _package_root)
