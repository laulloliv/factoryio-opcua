import asyncio
from enum import Enum, auto

from src.context import GlobalState, PlantContext
from src.schema.factory import FactorySchema

class InspectionStates(Enum):
    INITIAL = auto()
    IDLE = auto()
    INSPECTING = auto()
    STOPPED = auto()
    EMERGENCY = auto()

class BeltsStates(Enum):
    INITIAL = auto()
    BLUE = auto()
    GREEN = auto()

class InspectionManager:
    """
    Controls the flow of inspection and routing by color.
    """
    def __init__(self, opc, ctx: PlantContext, scan_time=0.1):
        self.opc = opc
        self.ctx = ctx
        self.state = InspectionStates.INITIAL
        self.belts_state = BeltsStates.INITIAL
        self.scan_time = scan_time

    async def _r(self, key):
        return await self.opc.read_node(key)

    async def _w(self, key, val):
        await self.opc.write_node(key, val)

    def _enter_state(self, new_state):
        self.state = new_state
        print(f"[STATION 2] Entered state: {self.state.name}")

    async def _set_blue_routing(self):
        await self._w(FactorySchema.OPC_SORTER_1_BLUE_LID_ACTUATOR[0], True)
        await self._w(FactorySchema.OPC_SORTER_1_GREEN_LID_ACTUATOR[0], False)

        await self._w(FactorySchema.OPC_BLUE_LID_BELT_1[0], True)
        await self._w(FactorySchema.OPC_BLUE_LID_BELT_2[0], True)

    async def _set_green_routing(self):
        await self._w(FactorySchema.OPC_SORTER_1_BLUE_LID_ACTUATOR[0], False)
        await self._w(FactorySchema.OPC_SORTER_1_GREEN_LID_ACTUATOR[0], True)

        await self._w(FactorySchema.OPC_GREEN_LID_BELT_1[0], True)
        await self._w(FactorySchema.OPC_GREEN_LID_BELT_2[0], True)

    async def _reset_safe_belts(self):
        if self.prev_state != BeltsStates.INITIAL:
            if self.prev_state == BeltsStates.BLUE:
                await self._set_blue_routing()
            if self.prev_state == BeltsStates.GREEN:
                await self._set_green_routing()

            self.prev_state = BeltsStates.INITIAL
            return True
        return False

    async def _set_safe_outputs(self):
        """
        Sets all actuators/signals to a safe state
        """
        try:
            await self._w(FactorySchema.OPC_BELT_2[0], False)
            await self._w(FactorySchema.OPC_BLUE_LID_BELT_1[0], False)
            await self._w(FactorySchema.OPC_BLUE_LID_BELT_2[0], False)
            await self._w(FactorySchema.OPC_GREEN_LID_BELT_1[0], False)
            await self._w(FactorySchema.OPC_GREEN_LID_BELT_2[0], False)
        except Exception as ex:
            print(f"[STATION 2] Error setting safe outputs: {ex}")
    
    async def _check_global_state(self) -> bool:
        gs = self.ctx.global_state

        if gs == GlobalState.STOPPED:
            if self.state != InspectionStates.STOPPED:
                self._enter_state(InspectionStates.STOPPED)
                await self._set_safe_outputs()
                await asyncio.sleep(self.scan_time)
                return False
        
        if gs == GlobalState.EMERGENCY:
            if self.state != InspectionStates.EMERGENCY:
                self._enter_state(InspectionStates.EMERGENCY)
                await self._set_safe_outputs()
                await asyncio.sleep(self.scan_time)
                return False

        if gs == GlobalState.RUNNING and self.state is InspectionStates.STOPPED:
            if await self._reset_safe_belts():
                self._enter_state(InspectionStates.INSPECTING)
            else:
                self._enter_state(InspectionStates.INITIAL)

        return True

    async def run_loop(self):

        self._enter_state(InspectionStates.INITIAL)
        
        while True:
            try:
                if not await self._check_global_state():
                    continue

                if self.state is InspectionStates.INITIAL:

                    await self._w(FactorySchema.OPC_BELT_2[0], False)
                    await self._w(FactorySchema.OPC_BLUE_LID_BELT_1[0], False)
                    await self._w(FactorySchema.OPC_BLUE_LID_BELT_2[0], False)
                    await self._w(FactorySchema.OPC_GREEN_LID_BELT_1[0], False)
                    await self._w(FactorySchema.OPC_GREEN_LID_BELT_2[0], False)

                    self._enter_state(InspectionStates.IDLE)

                if self.state is InspectionStates.IDLE:
                    self.prev_state = BeltsStates.INITIAL
                    entry = await self._r(FactorySchema.OPC_WRITE_TO_EXIT_BELT_SENSOR[0])
                    if entry:
                        await self._w(FactorySchema.OPC_BELT_2[0], True)
                        self._enter_state(InspectionStates.INSPECTING)

                elif self.state is InspectionStates.INSPECTING:

                    blue = await self._r(FactorySchema.OPC_BLUE_BASE_CAMERA_SENSOR[0])
                    green = await self._r(FactorySchema.OPC_GREEN_BASE_CAMERA_SENSOR[0])

                    await self._w(FactorySchema.OPC_SORTER_1_FORWARD_AND_POWERED_ACTUATOR[0], True)

                    if blue:
                        await self._set_blue_routing()
                        self.prev_state = BeltsStates.BLUE
                        self._enter_state(InspectionStates.IDLE)
                    if green:
                        await self._set_green_routing()
                        self.prev_state = BeltsStates.GREEN
                        self._enter_state(InspectionStates.IDLE)

                await asyncio.sleep(self.scan_time)

            except Exception as ex:
                print(f"[Station 2] Exception: {ex}")
                await asyncio.sleep(self.scan_time)
