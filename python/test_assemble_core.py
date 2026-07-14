import pytest

from assemble_core import (
    CarConfig,
    SEDAN,
    SUV,
    TRUCK,
    GM,
    TOYOTA,
    WIA,
    BROKEN_ENGINE,
    MANDO,
    CONTINENTAL,
    BOSCH_B,
    BOSCH_S,
    MOBIS,
    is_valid_range,
    check_compatibility,
)


@pytest.mark.parametrize(
    "step, ans, expected",
    [
        (0, 1, True),
        (0, 3, True),
        (0, 0, False),
        (0, 4, False),
        (1, 0, True),
        (1, 4, True),
        (1, -1, False),
        (1, 5, False),
        (2, 0, True),
        (2, 3, True),
        (2, -1, False),
        (2, 4, False),
        (3, 0, True),
        (3, 2, True),
        (3, -1, False),
        (3, 3, False),
        (4, 0, True),
        (4, 2, True),
        (4, -1, False),
        (4, 3, False),
    ],
)
def test_is_valid_range(step, ans, expected):
    assert is_valid_range(step, ans) is expected


def compatible_config():
    return CarConfig(car_type=SEDAN, engine=GM, brake=MANDO, steering=BOSCH_S)


def test_check_compatibility_no_violation():
    assert check_compatibility(compatible_config()) == []


def test_sedan_continental_violation():
    config = CarConfig(car_type=SEDAN, engine=GM, brake=CONTINENTAL, steering=BOSCH_S)
    assert check_compatibility(config) == ["Sedan에는 Continental제동장치 사용 불가"]


def test_suv_toyota_violation():
    config = CarConfig(car_type=SUV, engine=TOYOTA, brake=MANDO, steering=BOSCH_S)
    assert check_compatibility(config) == ["SUV에는 TOYOTA엔진 사용 불가"]


def test_truck_wia_violation():
    config = CarConfig(car_type=TRUCK, engine=WIA, brake=BOSCH_B, steering=BOSCH_S)
    assert check_compatibility(config) == ["Truck에는 WIA엔진 사용 불가"]


def test_truck_mando_violation():
    config = CarConfig(car_type=TRUCK, engine=GM, brake=MANDO, steering=BOSCH_S)
    assert check_compatibility(config) == ["Truck에는 Mando제동장치 사용 불가"]


def test_bosch_brake_requires_bosch_steering():
    config = CarConfig(car_type=SEDAN, engine=GM, brake=BOSCH_B, steering=MOBIS)
    assert check_compatibility(config) == [
        "Bosch제동장치에는 Bosch조향장치 이외 사용 불가"
    ]


def test_multiple_violations_reported_together():
    config = CarConfig(car_type=TRUCK, engine=WIA, brake=MANDO, steering=BOSCH_S)
    reasons = check_compatibility(config)
    assert reasons == [
        "Truck에는 WIA엔진 사용 불가",
        "Truck에는 Mando제동장치 사용 불가",
    ]


def test_broken_engine_alone_is_a_compatibility_violation():
    """RUN이 '엔진 고장'으로 실패하면 TEST도 반드시 FAIL을 반환해야 한다 (RUN/TEST 불일치 버그 수정)."""
    config = CarConfig(car_type=SEDAN, engine=BROKEN_ENGINE, brake=MANDO, steering=BOSCH_S)
    assert check_compatibility(config) == ["엔진이 고장나있습니다"]


def test_broken_engine_combined_with_other_violation_reports_both():
    config = CarConfig(car_type=SEDAN, engine=BROKEN_ENGINE, brake=CONTINENTAL, steering=BOSCH_S)
    assert check_compatibility(config) == [
        "Sedan에는 Continental제동장치 사용 불가",
        "엔진이 고장나있습니다",
    ]
