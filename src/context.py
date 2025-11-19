from enum import Enum, auto
import asyncio
from typing import Any

class GlobalState(Enum):
    INITIAL = auto()
    RUNNING = auto()
    STOPPED = auto()
    EMERGENCY = auto()

class PlantContext:
    def __init__(self):
        self.global_state = GlobalState.INITIAL
        self.run_event = asyncio.Event()
        print("[GLOBAL] -> INITIAL")
