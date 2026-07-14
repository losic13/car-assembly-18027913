from dataclasses import dataclass
from typing import Optional

SEDAN = 1
SUV = 2
TRUCK = 3

GM = 1
TOYOTA = 2
WIA = 3
BROKEN_ENGINE = 4

MANDO = 1
CONTINENTAL = 2
BOSCH_B = 3

BOSCH_S = 1
MOBIS = 2

RANGE_ERROR_MESSAGES = {
    0: "ERROR :: 차량 타입은 1 ~ 3 범위만 선택 가능",
    1: "ERROR :: 엔진은 1 ~ 4 범위만 선택 가능",
    2: "ERROR :: 제동장치는 1 ~ 3 범위만 선택 가능",
    3: "ERROR :: 조향장치는 1 ~ 2 범위만 선택 가능",
    4: "ERROR :: Run 또는 Test 중 하나를 선택 필요",
}


@dataclass
class CarConfig:
    car_type: Optional[int] = None
    engine: Optional[int] = None
    brake: Optional[int] = None
    steering: Optional[int] = None


def is_valid_range(step, ans):
    if step == 0:
        return 1 <= ans <= 3
    if step == 1:
        return 0 <= ans <= 4
    if step == 2:
        return 0 <= ans <= 3
    if step == 3:
        return 0 <= ans <= 2
    if step == 4:
        return 0 <= ans <= 2
    return True


def check_compatibility(config: CarConfig):
    """호환 불가 규칙 위반 사유 목록을 반환한다. 비어있으면 호환 가능."""
    reasons = []
    if config.car_type == SEDAN and config.brake == CONTINENTAL:
        reasons.append("Sedan에는 Continental제동장치 사용 불가")
    if config.car_type == SUV and config.engine == TOYOTA:
        reasons.append("SUV에는 TOYOTA엔진 사용 불가")
    if config.car_type == TRUCK and config.engine == WIA:
        reasons.append("Truck에는 WIA엔진 사용 불가")
    if config.car_type == TRUCK and config.brake == MANDO:
        reasons.append("Truck에는 Mando제동장치 사용 불가")
    if config.brake == BOSCH_B and config.steering != BOSCH_S:
        reasons.append("Bosch제동장치에는 Bosch조향장치 이외 사용 불가")
    if config.engine == BROKEN_ENGINE:
        reasons.append("엔진이 고장나있습니다")
    return reasons
