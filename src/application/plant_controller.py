import asyncio
from src.server import OPC
from src.schema.factory import FactorySchema
from src.context import PlantContext, GlobalState

class PlantController:
    def __init__(self, ctx: PlantContext, opc: OPC):
        self.ctx = ctx
        self.opc = opc

    async def _r(self, key):
        return await self.opc.read_node(key)

    async def run(self):

        while True:
            start_button = await self._r(FactorySchema.OPC_START_BUTTON[0])
            stop_button = await self._r(FactorySchema.OPC_STOP_BUTTON[0])
            emergency_button = await self._r(FactorySchema.OPC_EMERGENCY_BUTTON[0])
            reset_button = await self._r(FactorySchema.OPC_RESET_BUTTON[0])

            if start_button:
                await self._handle_start()

            if not stop_button:
                await self._handle_stop()

            if emergency_button:
                await self._handle_emergency()

            if reset_button:
                await self._handle_reset()

            await asyncio.sleep(0.05)

    async def _handle_start(self):
        if self.ctx.global_state != GlobalState.RUNNING \
            and self.ctx.global_state != GlobalState.EMERGENCY:
            
            self.ctx.global_state = GlobalState.RUNNING
            self.ctx.run_event.set()
            print("[GLOBAL] -> RUNNING")

    async def _handle_stop(self):
        if self.ctx.global_state != GlobalState.STOPPED \
            and self.ctx.global_state != GlobalState.EMERGENCY:
            
            self.ctx.global_state = GlobalState.STOPPED
            self.ctx.run_event.clear()
            print("[GLOBAL] -> STOPPED")

    async def _handle_emergency(self):
        if self.ctx.global_state != GlobalState.EMERGENCY:
            self.ctx.global_state = GlobalState.EMERGENCY
            self.ctx.run_event.clear()
            print("[GLOBAL] -> EMERGENCY")

    async def _handle_reset(self):
        if self.ctx.global_state == GlobalState.EMERGENCY:
            self.ctx.global_state = GlobalState.INITIAL
            self.ctx.run_event.clear()
            print("[GLOBAL] -> INITIAL")
