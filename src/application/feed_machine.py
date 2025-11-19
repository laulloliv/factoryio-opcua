import asyncio
from enum import Enum, auto

from src.context import GlobalState, PlantContext
from src.schema.factory import FactorySchema

class FeedStates(Enum):
    INITIAL = auto()
    IDLE = auto()
    FEEDING = auto()
    PROCESSING = auto()
    STOPPED = auto()
    EMERGENCY = auto()

class FeedMachineManager:
    """
    Controls: Conveyor belt 1 + Main machine.
    """
    def __init__(self, opc, ctx: PlantContext, scan_time=0.1, timeouts=None):
        self.opc = opc
        self.ctx = ctx
        self.state = FeedStates.IDLE
        self.scan_time = scan_time

        self.timeouts = {
            "feeding": 30.0,
            "processing": 120.0,
        }

        if timeouts:
            self.timeouts.update(timeouts)

        self._state_start_ts = None

    async def _r(self, key):
        return await self.opc.read_node(key)

    async def _w(self, key, val):
        await self.opc.write_node(key, val)

    def _enter_state(self, new_state):
        self.state = new_state
        print(f"[STATION 1] Entered state: {self.state.name}")
        self._state_start_ts = asyncio.get_event_loop().time()

    def _timeout_elapsed(self, key):
        if self._state_start_ts is None:
            return False
        return (asyncio.get_event_loop().time() - self._state_start_ts) > self.timeouts[key]
    
    async def _set_safe_outputs(self):
        """
        Sets all actuators/signals to a safe state
        """
        try:
            await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], False)
            await self._w(FactorySchema.OPC_MACHINE_START_BUTTON[0], False)
            await self._w(FactorySchema.START_BUTTON_0_LIGHT[0], False)
            await self._w(FactorySchema.OPC_ENTRANCE_EMITER[0], True)

        except Exception as ex:
            print(f"[STATION 1] Error setting safe outputs: {ex}")
    
    async def _check_global_state(self) -> bool:
        gs = self.ctx.global_state

        if gs == GlobalState.STOPPED:
            if self.state != FeedStates.STOPPED:
                self._enter_state(FeedStates.STOPPED)
                await self._set_safe_outputs()
                await asyncio.sleep(self.scan_time)
                return False
        
        if gs == GlobalState.EMERGENCY:
            if self.state != FeedStates.EMERGENCY:
                self._enter_state(FeedStates.EMERGENCY)
                await self._set_safe_outputs()
                await asyncio.sleep(self.scan_time)
                return False

        if gs == GlobalState.RUNNING and self.state is FeedStates.STOPPED:
            self._enter_state(FeedStates.INITIAL)

        return True

    async def run_loop(self):
        e_stop = False

        await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], False)
        await self._w(FactorySchema.OPC_MACHINE_START_BUTTON[0], False)
        await self._w(FactorySchema.OPC_ENTRANCE_EMITER[0], True)

        self._enter_state(FeedStates.INITIAL)

        while True:
            try:

                if not await self._check_global_state():
                    continue

                if self.state is FeedStates.INITIAL:
                    await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], False)
                    await self._w(FactorySchema.OPC_MACHINE_START_BUTTON[0], False)

                    start_button = bool(await self._r(FactorySchema.OPC_START_BUTTON[0]))

                    machine_ready = not bool(await self._r(FactorySchema.OPC_MACHINE_IS_BUSY[0]))

                    if machine_ready and not e_stop and start_button:
                        await self._w(FactorySchema.START_BUTTON_0_LIGHT[0], True)
                        await self._w(FactorySchema.STOP_BUTTON_0_LIGHT[0], False)
                        self._enter_state(FeedStates.FEEDING)

                elif self.state is FeedStates.IDLE:
                    belt_1_ready = bool(await self._r(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0]))
                    machine_ready = not bool(await self._r(FactorySchema.OPC_MACHINE_IS_BUSY[0]))

                    start_button = bool(await self._r(FactorySchema.OPC_START_BUTTON[0]))

                    if machine_ready and not e_stop and not belt_1_ready:
                        self._enter_state(FeedStates.FEEDING)

                elif self.state is FeedStates.FEEDING:
                    await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], True)

                    sensor_entry = int(await self._r(FactorySchema.OPC_VISION_SENSOR_1[0]))
                    # stop_button = int(await self._r(FactorySchema.OPC_STOP_BUTTON[0]))
  
                    # if not stop_button:
                    #     await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], False)
                    #     await self._w(FactorySchema.START_BUTTON_0_LIGHT[0], False)
                    #     await self._w(FactorySchema.STOP_BUTTON_0_LIGHT[0], True)
                    #     self._enter_state(FeedStates.INITIAL)

                    if sensor_entry != 0:
                        await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], False)
                        await self._w(FactorySchema.OPC_MACHINE_START_BUTTON[0], True)
                        self._enter_state(FeedStates.PROCESSING)
                    elif self._timeout_elapsed("feeding"):
                        await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], False)

                elif self.state is FeedStates.PROCESSING:
                    await self._w(FactorySchema.START_BUTTON_0_LIGHT[0], False)
                    await self._w(FactorySchema.STOP_BUTTON_0_LIGHT[0], True)
                    machine_done = bool(await self._r(FactorySchema.OPC_MACHINE_IS_BUSY[0])) == False
                    if machine_done:
                        self._enter_state(FeedStates.IDLE)

                await asyncio.sleep(self.scan_time)

            except Exception as ex:
                await self._w(FactorySchema.OPC_ROLLER_CONVEYOR_4M0[0], False)
                print(f"[Station 1] Exception: {ex}")
                await asyncio.sleep(self.scan_time)
