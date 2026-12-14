from typing import Set, Tuple

import pytest
from commonwealth.utils.general import CpuType
from flight_controller_detector.linux import cps_signal_board, navigator
from flight_controller_detector.linux.cps_signal_board import CPSSignalBoard
from flight_controller_detector.linux.detector import LinuxFlightControllerDetector
from flight_controller_detector.linux.linux_boards import LinuxFlightController
from flight_controller_detector.linux.navigator import NavigatorPi4
from typedefs import Platform, PlatformType

SIGNAL_BOARD = {(1, 0x48), (4, 0x40), (6, 0x14)}
NAVIGATOR = {(1, 0x48), (4, 0x40), (1, 0x76), (1, 0x1E)}


def fake_bus(monkeypatch: pytest.MonkeyPatch, devices: Set[Tuple[int, int]]) -> None:
    monkeypatch.setattr(
        LinuxFlightController,
        "check_for_i2c_device",
        lambda _self, bus, address: (bus, address) in devices,
    )
    for module in (cps_signal_board, navigator):
        monkeypatch.setattr(module, "get_cpu_type", lambda: CpuType.PI4)
    LinuxFlightControllerDetector.previously_detected = None


def test_signal_board_is_detected(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_bus(monkeypatch, SIGNAL_BOARD)
    board = LinuxFlightControllerDetector.detect_boards(ignore_cache=True)
    assert isinstance(board, CPSSignalBoard)
    assert board.platform in (Platform.CPSSignal, Platform.CPSSignal64)
    assert board.platform.type == PlatformType.Linux
    assert board.name.startswith("CPS Signal Board")


def test_navigator_is_still_a_navigator(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_bus(monkeypatch, NAVIGATOR)
    board = LinuxFlightControllerDetector.detect_boards(ignore_cache=True)
    assert type(board) is NavigatorPi4  # pylint: disable=unidiomatic-typecheck


def test_no_board_without_compass(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_bus(monkeypatch, {(1, 0x48), (4, 0x40)})
    assert LinuxFlightControllerDetector.detect_boards(ignore_cache=True) is None
