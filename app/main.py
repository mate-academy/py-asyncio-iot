import asyncio
import time
from typing import Awaitable, Any

from iot.devices import HueLightDevice, SmartSpeakerDevice, SmartToiletDevice
from iot.message import Message, MessageType
from iot.service import IOTService


async def main() -> None:
    # create an IOT service
    service = IOTService()

    # create and register a few devices
    h_light = HueLightDevice()
    speaker = SmartSpeakerDevice()
    toilet = SmartToiletDevice()
    devices = [h_light, speaker, toilet]
    h_light_id, speaker_id, toilet_id = await service.register_devices(devices)

    # create a few programs
    async def run_sequence(*functions: Awaitable[Any]) -> None:
        for function in functions:
            await function

    async def run_parallel(*functions: Awaitable[Any]) -> None:
        await asyncio.gather(*functions)

    async def wake_up_program() -> None:
        await run_sequence(
            run_parallel(
                service.send_msg(Message(h_light_id, MessageType.SWITCH_ON)),
                service.send_msg(Message(speaker_id, MessageType.SWITCH_ON))
            ),
            service.send_msg(
                Message(
                    speaker_id,
                    MessageType.PLAY_SONG,
                    "Rick Astley - Never Gonna Give You Up"
                )
            )
        )

    async def sleep_program() -> None:
        await run_sequence(
            service.send_msg(Message(toilet_id, MessageType.FLUSH)),
            run_parallel(
                service.send_msg(Message(toilet_id, MessageType.CLEAN)),
                service.send_msg(Message(h_light_id, MessageType.SWITCH_OFF)),
                service.send_msg(Message(speaker_id, MessageType.SWITCH_OFF))
            )
        )

    # run the programs
    return await run_sequence(wake_up_program(), sleep_program())


if __name__ == "__main__":
    start = time.perf_counter()
    asyncio.run(main())
    end = time.perf_counter()

    print("Elapsed:", end - start)
