import asyncio
from src.application.plant_controller import PlantController
from src.context import PlantContext
from src.server import OPC

from src.application.inspection import InspectionManager
from src.application.feed_machine import FeedMachineManager
from src.application.blue_cart import BlueCartManager
from src.application.green_cart import GreenCartManager

async def main():

    server = OPC()

    await server.start_server()

    ctx = PlantContext()
    
    plant_controller = PlantController(ctx=ctx, opc=server)
    feed_machine = FeedMachineManager(ctx=ctx, opc=server)
    inspection = InspectionManager(ctx=ctx, opc=server) 
    blue_cart = BlueCartManager(ctx=ctx, opc=server)
    green_cart = GreenCartManager(ctx=ctx, opc=server)

    tasks = [
            asyncio.create_task(plant_controller.run(), name="GlobalManager"),
            asyncio.create_task(feed_machine.run_loop(), name="FeedMachineManager"),
            asyncio.create_task(inspection.run_loop(), name="InspectionManager"),
            asyncio.create_task(blue_cart.run_loop(), name="BlueCartManager"),
            asyncio.create_task(green_cart.run_loop(), name="GreenCartManager"),
        ]

    print("🚀 Starting all FSM loops...")

    try:
        await asyncio.gather(*tasks)
    except asyncio.CancelledError:
        print("⚠️ FSMs cancelled.")
    except KeyboardInterrupt:
        print("🛑 Interrupted by user.")
    finally:
        # Finaliza com segurança
        print("🔻 Stopping OPC server...")
        await server.stop_server()

if __name__ == "__main__":
    asyncio.run(main())
