import asyncio
from enum import Enum, auto

from src.schema.factory import FactorySchema

class InspectionStates(Enum):
    INITIAL = auto()
    IDLE = auto()
    INSPECTING = auto()

class InspectionManager:
    """
    Controls the flow of inspection and routing by color.
    """
    def __init__(self, opc, scan_time=0.1):
        self.opc = opc
        self.state = InspectionStates.INITIAL
        self.scan_time = scan_time

    async def _r(self, key):
        return await self.opc.read_node(key)

    async def _w(self, key, val):
        await self.opc.write_node(key, val)

    def _enter_state(self, new_state):
        self.state = new_state
        print(f"[STATION 2] Entered state: {self.state.name}")

    async def run_loop(self):

        self._enter_state(InspectionStates.INITIAL)
        
        while True:
            try:
                if self.state is InspectionStates.INITIAL:

                    await self._w(FactorySchema.OPC_BELT_2[0], False)
                    await self._w(FactorySchema.OPC_BLUE_LID_BELT_1[0], False)
                    await self._w(FactorySchema.OPC_BLUE_LID_BELT_2[0], False)
                    await self._w(FactorySchema.OPC_GREEN_LID_BELT_1[0], False)
                    await self._w(FactorySchema.OPC_GREEN_LID_BELT_2[0], False)

                    self._enter_state(InspectionStates.IDLE)

                if self.state is InspectionStates.IDLE:
                    entry = await self._r(FactorySchema.OPC_WRITE_TO_EXIT_BELT_SENSOR[0])
                    if entry:
                        await self._w(FactorySchema.OPC_BELT_2[0], True)
                        self._enter_state(InspectionStates.INSPECTING)

                elif self.state is InspectionStates.INSPECTING:

                    blue = await self._r(FactorySchema.OPC_BLUE_BASE_CAMERA_SENSOR[0])
                    green = await self._r(FactorySchema.OPC_GREEN_BASE_CAMERA_SENSOR[0])

                    await self._w(FactorySchema.OPC_SORTER_1_FORWARD_AND_POWERED_ACTUATOR[0], True)

                    if blue:
                        await self._w(FactorySchema.OPC_SORTER_1_BLUE_LID_ACTUATOR[0], True)
                        await self._w(FactorySchema.OPC_SORTER_1_GREEN_LID_ACTUATOR[0], False)

                        await self._w(FactorySchema.OPC_BLUE_LID_BELT_1[0], True)
                        await self._w(FactorySchema.OPC_BLUE_LID_BELT_2[0], True)
                        self._enter_state(InspectionStates.IDLE)
                    if green:
                        await self._w(FactorySchema.OPC_SORTER_1_BLUE_LID_ACTUATOR[0], False)
                        await self._w(FactorySchema.OPC_SORTER_1_GREEN_LID_ACTUATOR[0], True)

                        await self._w(FactorySchema.OPC_GREEN_LID_BELT_1[0], True)
                        await self._w(FactorySchema.OPC_GREEN_LID_BELT_2[0], True)
                        self._enter_state(InspectionStates.IDLE)

                await asyncio.sleep(self.scan_time)

            except Exception as ex:
                print(f"[Station 2] Exception: {ex}")
                await asyncio.sleep(self.scan_time)
