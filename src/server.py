import asyncio
from collections import defaultdict

from asyncua import ua
from asyncua.server import Server

from src.schema.factory import FactorySchema

class OPC:
    OPCUA_ENDPOINT = "opc.tcp://0.0.0.0:4840/freeopcua/server/"
    OPCUA_SERVER_NAME = "FactoryIO_OPC_Server"
    OPCUA_URI = "http://factoryio.local/opcua/"

    def __init__(self):
        self._schema_cls = FactorySchema
        self.server: Server | None = None
        self.idx: int | None = None
        self.FactoryEntity = None

    async def _create(self):
        self.server = Server()
        await self.server.init()
        self.server.set_endpoint(self.OPCUA_ENDPOINT)
        self.server.set_server_name(self.OPCUA_SERVER_NAME)
        await self.server.set_application_uri("urn:freeopcua:python:server")
        self.server.set_security_policy([
            ua.SecurityPolicyType.Basic256Sha256_SignAndEncrypt,
            ua.SecurityPolicyType.Basic256Sha256_Sign,
            ua.SecurityPolicyType.NoSecurity
        ])

        self._axis_locks = defaultdict(asyncio.Lock)
        
        await self.server.load_certificate("../certificates/server_cert.pem")
        await self.server.load_private_key("../certificates/server_key.pem")

        self.idx = await self.server.register_namespace(self.OPCUA_URI)

        objects = self.server.nodes.objects
        self.FactoryEntity = await objects.add_object(self.idx, "FactoryIO")
        await self._create_schema()

    async def _create_schema(self):
        factory_plant_schema = {
            value[0]: value[1]
            for name, value in self._schema_cls.__dict__.items()
            if not name.startswith("__") and not callable(value)
        }
        for name, value in factory_plant_schema.items():
            await self._set_variable(name, value)

    async def _set_variable(self, name, value, writable=True):
        var = await self.FactoryEntity.add_variable(self.idx, name, value)
        if writable:
            await var.set_writable()
        return var

    async def start_server(self):
        if self.server is None:
            await self._create()
        await self.server.start()
        print(f"✅ Servidor OPC UA (async) em {self.OPCUA_ENDPOINT}")

    async def stop_server(self):
        if self.server:
            await self.server.stop()
            print("🛑 Servidor OPC UA (async) parado.")

    async def get_node(self, name: str):
        children = await self.FactoryEntity.get_children()
        for ch in children:
            bname = await ch.read_browse_name()
            if bname.Name == name:
                return ch
        raise KeyError(f"Node '{name}' não encontrado em FactoryIO")

    async def read_node(self, name: str):
        node = await self.get_node(name)
        return await node.read_value()

    async def write_node(self, name: str, value):
        node = await self.get_node(name)
        await node.write_value(value)


    async def handler_move_axis(self, axis: str, position: float, timeout=500):
        axis_setpoint_map = {
            "blue_x": FactorySchema.OPC_BLUE_X_SET_POINT[0],
            "blue_z": FactorySchema.OPC_BLUE_Z_SET_POINT[0],
            "green_x": FactorySchema.OPC_GREEN_X_SET_POINT[0],
            "green_z": FactorySchema.OPC_GREEN_Z_SET_POINT[0],
        }

        axis_moving_map = {
            "blue_x": FactorySchema.OPC_BLUE_LID_X_MOVING_SENSOR[0],
            "blue_z": FactorySchema.OPC_BLUE_LID_Z_MOVING_SENSOR[0],
            "green_x": FactorySchema.OPC_GREEN_LID_X_MOVING_SENSOR[0],
            "green_z": FactorySchema.OPC_GREEN_LID_Z_MOVING_SENSOR[0],
        }

        if axis not in axis_setpoint_map:
            raise ValueError(f"Axis '{axis}' invalid for movement.")

        setpoint_node = axis_setpoint_map[axis]
        moving_node = axis_moving_map[axis]

        async with self._axis_locks[axis]:
            await self.write_node(setpoint_node, float(position))

            loop = asyncio.get_event_loop()
            start = loop.time()
            timeout_s = timeout / 1000.0
            poll = 0.05  # 50 ms

            await asyncio.sleep(0.05)

            # Wait Start Moving (False -> True)
            while True:
                is_moving = await self.read_node(moving_node)
                if is_moving:
                    break
                if (loop.time() - start) > timeout_s:
                    return False
                await asyncio.sleep(poll)

            # Wait Stop Moving (True -> False)
            while True:
                is_moving = await self.read_node(moving_node)
                if not is_moving:
                    return True
                if (loop.time() - start) > timeout_s:
                    return False
                await asyncio.sleep(poll)