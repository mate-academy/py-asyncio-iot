import asyncio
import functools
import random
import string
from typing import Any, Awaitable, Callable, Protocol

from .message import Message, MessageType


def generate_id(length: int = 8) -> str:
    return "".join(random.choices(string.ascii_uppercase, k=length))


async def run_sequence(*functions: Awaitable[Any]) -> None:
    for function in functions:
        await function


async def run_parallel(*functions: Awaitable[Any]) -> None:
    await asyncio.gather(*functions)


def log_program(
    program: Callable[..., Awaitable[None]]
) -> Callable[..., Awaitable[None]]:
    @functools.wraps(program)
    async def wrapper(*args: Any, **kwargs: Any) -> None:
        print("=====RUNNING PROGRAM======")
        await program(*args, **kwargs)
        print("=====END OF PROGRAM======")

    return wrapper


# Protocol is very similar to ABC, but uses duck typing
# so devices should not inherit for it
# (if it walks like a duck, and quacks like a duck, it's a duck)
class Device(Protocol):
    async def connect(self) -> None:
        ...

    async def disconnect(self) -> None:
        ...

    async def send_message(self, message_type: MessageType, data: str) -> None:
        ...


class IOTService:
    def __init__(self) -> None:
        self.devices: dict[str, Device] = {}

    async def register_device(self, device: Device) -> str:
        await device.connect()
        device_id = generate_id()
        self.devices[device_id] = device
        return device_id

    async def register_devices(self, *devices: Device) -> list[str]:
        return await asyncio.gather(
            *(self.register_device(device) for device in devices)
        )

    async def unregister_device(self, device_id: str) -> None:
        await self.devices[device_id].disconnect()
        del self.devices[device_id]

    def get_device(self, device_id: str) -> Device:
        return self.devices[device_id]

    async def send_msg(self, msg: Message) -> None:
        await self.devices[msg.device_id].send_message(msg.msg_type, msg.data)

    @log_program
    async def wake_up(self, hue_light_id: str, speaker_id: str) -> None:
        await run_parallel(
            self.send_msg(Message(hue_light_id, MessageType.SWITCH_ON)),
            run_sequence(
                self.send_msg(Message(speaker_id, MessageType.SWITCH_ON)),
                self.send_msg(
                    Message(
                        speaker_id,
                        MessageType.PLAY_SONG,
                        "Rick Astley - Never Gonna Give You Up",
                    )
                ),
            ),
        )

    @log_program
    async def sleep(
        self, hue_light_id: str, speaker_id: str, toilet_id: str
    ) -> None:
        await run_parallel(
            self.send_msg(Message(hue_light_id, MessageType.SWITCH_OFF)),
            self.send_msg(Message(speaker_id, MessageType.SWITCH_OFF)),
            run_sequence(
                self.send_msg(Message(toilet_id, MessageType.FLUSH)),
                self.send_msg(Message(toilet_id, MessageType.CLEAN)),
            ),
        )
