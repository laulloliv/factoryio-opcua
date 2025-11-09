import asyncio
from src.server import OPC

from src.application.inspection import InspectionManager
from src.application.feed_machine import FeedMachineManager
from src.application.blue_cart import BlueCartManager
from src.application.green_cart import GreenCartManager

async def main():

    server = OPC()

    await server.start_server()

    feed_machine = FeedMachineManager(server)
    inspection = InspectionManager(server) 
    blue_cart = BlueCartManager(server)
    green_cart = GreenCartManager(server)

    tasks = [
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
