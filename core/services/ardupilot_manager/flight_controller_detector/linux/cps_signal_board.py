import platform
from typing import Any, ClassVar, Dict, Optional, Tuple

from commonwealth.utils.general import CpuType, get_cpu_type
from elftools.elf.elffile import ELFFile
from flight_controller_detector.linux.navigator import NavigatorPi4
from typedefs import Platform


def running_64bit_userland() -> bool:
    """Same check as Navigator: a 64-bit kernel can run a 32-bit userland, so look at the interpreter."""
    if platform.machine() != "aarch64":
        return False
    with open("/proc/self/exe", "rb") as f:
        return bool(ELFFile(f).get_machine_arch() == "AArch64")


class CPSSignalBoard(NavigatorPi4):
    """CPS Signal board V2: a Raspberry Pi 4 HAT on the Navigator buses.

    It has the Navigator's PWM generator and ADC at the same addresses, but no
    onboard barometer or I2C1 magnetometer: its compass is a BMM350 on I2C6.
    It runs its own ArduPilot build (board CPSSignal / CPSSignal64).
    """

    manufacturer: Optional[str] = "CPS"

    required_devices: ClassVar[Dict[str, Tuple[int, int]]] = {
        "ADS1115": (0x48, 1),
        "PCA9685": (0x40, 4),
    }

    magnetometer_devices: ClassVar[Dict[str, Tuple[int, int]]] = {
        "BMM350": (0x14, 6),
    }

    def __init__(self, **data: Any) -> None:
        super().__init__(**data)
        if running_64bit_userland():
            self.name = "CPS Signal Board 64"
            self.platform = Platform.CPSSignal64
        else:
            self.name = "CPS Signal Board"
            self.platform = Platform.CPSSignal

    def detect(self) -> bool:
        # A real Navigator is detected first, by NavigatorPi4, because it also has
        # the BME280 and its I2C1 magnetometer.
        if not get_cpu_type() == CpuType.PI4:
            return False
        required_ok = all(self.check_for_i2c_device(bus, address) for address, bus in self.required_devices.values())
        magnetometer_ok = any(
            self.check_for_i2c_device(bus, address) for address, bus in self.magnetometer_devices.values()
        )
        return required_ok and magnetometer_ok
