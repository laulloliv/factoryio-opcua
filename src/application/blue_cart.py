import asyncio
from enum import Enum, auto

from src.context import GlobalState, PlantContext
from src.schema.factory import FactorySchema

class PickingStates(Enum):
    INITIAL = auto()
    IDLE = auto()
    TRANSFERRING = auto()
    STOPPED = auto()
    EMERGENCY = auto()

class BlueCartManager:
    """
    Controls the flow of placement for the blue cart.
    """
    def __init__(self, opc, ctx: PlantContext, scan_time=0.1):
        self.opc = opc
        self.ctx = ctx
        self.scan_time = scan_time
        self.state = PickingStates.INITIAL

    async def _r(self, key):
        return await self.opc.read_node(key)

    async def _w(self, key, val):
        await self.opc.write_node(key, val)

    def _enter_state(self, new_state):
        self.state = new_state
        print(f"[STATION 3] Entered state: {self.state.name}")

    async def _set_safe_outputs(self):
        """
        Sets all actuators/signals to a safe state
        """
        try:
            # Belts paradas
            await self._w(FactorySchema.OPC_BLUE_LID_BELT_1[0], False)
            await self._w(FactorySchema.OPC_BLUE_LID_BELT_2[0], False)
        except Exception as ex:
            print(f"[STATION 3] Error setting safe outputs: {ex}")
    
    async def _check_global_state(self) -> bool:
        gs = self.ctx.global_state

        if gs == GlobalState.STOPPED:
            if self.state != PickingStates.STOPPED:
                self._enter_state(PickingStates.STOPPED)
                await self._set_safe_outputs()
                await asyncio.sleep(self.scan_time)
                return False
        
        if gs == GlobalState.EMERGENCY:
            if self.state != PickingStates.EMERGENCY:
                self._enter_state(PickingStates.EMERGENCY)
                await self._set_safe_outputs()
                await asyncio.sleep(self.scan_time)
                return False

        if gs == GlobalState.RUNNING and self.state is PickingStates.STOPPED:
            self._enter_state(PickingStates.INITIAL)

        return True

    async def run_loop(self):

        await self._w(FactorySchema.OPC_BELT_2[0], True)
        await self._w(FactorySchema.OPC_REMOVE_BLUE_EMITTER[0], True)
        self._enter_state(PickingStates.INITIAL)

        while True:
            try:

                if not await self._check_global_state():
                    continue

                if self.state is PickingStates.INITIAL:
                    entry = await self._r(FactorySchema.OPC_BLUE_LID_POSITIONED_SENSOR[0])

                    if entry:
                        print("Item detected for picking.")
                        self._enter_state(PickingStates.IDLE)


                if self.state is PickingStates.IDLE:
                    await asyncio.sleep(0.5)
                    await self._w(FactorySchema.OPC_BLUE_LID_POSITIONED_CLAMP[0], True)
                    positioned = await self._r(FactorySchema.OPC_BLUE_LID_SENSOR_CLAMP[0])

                    if positioned:
                        await asyncio.sleep(0.5)

                        await self._w(FactorySchema.OPC_BLUE_LID_BELT_1[0], False)
                        await self._w(FactorySchema.OPC_BLUE_LID_BELT_2[0], False)

                        self._enter_state(PickingStates.TRANSFERRING)


                elif self.state is PickingStates.TRANSFERRING:
  
                    await self._w(FactorySchema.OPC_BLUE_LID_POSITIONED_CLAMP[0], True)
        
                    await self.opc.handler_move_axis("blue_x", 9.5)
                    await self.opc.handler_move_axis("blue_z", 10.0)

                    await self._w(FactorySchema.OPC_BLUE_LID_GRAB_ACTUATOR[0], True)
        
                    await self.opc.handler_move_axis("blue_z", 0.0)
                    await self.opc.handler_move_axis("blue_x", 1.0)
                    
                    await self._w(FactorySchema.OPC_BLUE_LID_POSITIONED_CLAMP[0], False)

                    await self.opc.handler_move_axis("blue_z", 10.0)
                    await self._w(FactorySchema.OPC_BLUE_LID_GRAB_ACTUATOR[0], False)

                    await self.opc.handler_move_axis("blue_z", 0.0)

                    self._enter_state(PickingStates.INITIAL)

                await asyncio.sleep(self.scan_time)

            except Exception as ex:
                print(f"[Station 3] Exception: {ex}")
                await asyncio.sleep(self.scan_time)
