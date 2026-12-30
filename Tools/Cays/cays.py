"""Shared survey measurements in Unity metres."""
from __future__ import annotations

TOWER = "LastWhistle"
SHIP = "DeadLetter"
ARCH = "TideEye"
CLAM = "DawnShell"
NAMES = TOWER, SHIP, ARCH, CLAM

BED = -3.26
TIDE = .39
SWELL = .033
STEP = .21
TREAD = .30
LANDING = 1.60
TOP = .60
CAUSEWAY = TOP-4*STEP
DECK = TOP-2*STEP
ACCESS = 1.72
CROWN = 3.52
REED = .78
SHELL = 3.04
HINGE = SHELL+.226
