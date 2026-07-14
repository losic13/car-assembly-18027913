import time
import sys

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
    RANGE_ERROR_MESSAGES,
    is_valid_range,
    check_compatibility,
)

CLEAR_SCREEN = "\033[H\033[2J"


def delay(ms):
    t = ms / 1000.0
    time.sleep(t)


def clear():
    sys.stdout.write(CLEAR_SCREEN)
    sys.stdout.flush()


def show_menu(step):
    clear()
    if step == 0:
        print("        ______________")
        print("       /|            |")
        print("  ____/_|_____________|____")
        print(" |                      O  |")
        print(" '-(@)----------------(@)--'")
        print("===============================")
        print("어떤 차량 타입을 선택할까요?")
        print("1. Sedan")
        print("2. SUV")
        print("3. Truck")
    elif step == 1:
        print("어떤 엔진을 탑재할까요?")
        print("0. 뒤로가기")
        print("1. GM")
        print("2. TOYOTA")
        print("3. WIA")
        print("4. 고장난 엔진")
    elif step == 2:
        print("어떤 제동장치를 선택할까요?")
        print("0. 뒤로가기")
        print("1. MANDO")
        print("2. CONTINENTAL")
        print("3. BOSCH")
    elif step == 3:
        print("어떤 조향장치를 선택할까요?")
        print("0. 뒤로가기")
        print("1. BOSCH")
        print("2. MOBIS")
    elif step == 4:
        print("멋진 차량이 완성되었습니다.")
        print("0. 처음 화면으로 돌아가기")
        print("1. RUN")
        print("2. Test")
    print("===============================")


def select_car_type(config, a):
    config.car_type = a
    if a == SEDAN:
        print("차량 타입으로 Sedan을 선택하셨습니다.")
    elif a == SUV:
        print("차량 타입으로 SUV을 선택하셨습니다.")
    elif a == TRUCK:
        print("차량 타입으로 Truck을 선택하셨습니다.")


def select_engine(config, a):
    config.engine = a
    if a == GM:
        print("GM 엔진을 선택하셨습니다.")
    elif a == TOYOTA:
        print("TOYOTA 엔진을 선택하셨습니다.")
    elif a == WIA:
        print("WIA 엔진을 선택하셨습니다.")
    elif a == BROKEN_ENGINE:
        print("고장난 엔진을 선택하셨습니다.")


def select_brake(config, a):
    config.brake = a
    if a == MANDO:
        print("MANDO 제동장치를 선택하셨습니다.")
    elif a == CONTINENTAL:
        print("CONTINENTAL 제동장치를 선택하셨습니다.")
    elif a == BOSCH_B:
        print("BOSCH 제동장치를 선택하셨습니다.")


def select_steering(config, a):
    config.steering = a
    if a == BOSCH_S:
        print("BOSCH 조향장치를 선택하셨습니다.")
    elif a == MOBIS:
        print("MOBIS 조향장치를 선택하셨습니다.")


def run_produced_car(config):
    reasons = check_compatibility(config)
    if reasons:
        if config.engine == BROKEN_ENGINE:
            print("엔진이 고장나있습니다.")
            print("자동차가 움직이지 않습니다.")
        else:
            print("자동차가 동작되지 않습니다")
        return

    if config.car_type == SEDAN:
        print("Car Type : Sedan")
    elif config.car_type == SUV:
        print("Car Type : SUV")
    elif config.car_type == TRUCK:
        print("Car Type : Truck")

    if config.engine == GM:
        print("Engine   : GM")
    elif config.engine == TOYOTA:
        print("Engine   : TOYOTA")
    elif config.engine == WIA:
        print("Engine   : WIA")

    if config.brake == MANDO:
        print("Brake    : Mando")
    elif config.brake == CONTINENTAL:
        print("Brake    : Continental")
    elif config.brake == BOSCH_B:
        print("Brake    : Bosch")

    if config.steering == BOSCH_S:
        print("Steering : Bosch")
    elif config.steering == MOBIS:
        print("Steering : Mobis")

    print("자동차가 동작됩니다.")


def test_produced_car(config):
    reasons = check_compatibility(config)
    if reasons:
        print("FAIL\n" + "\n".join(reasons))
    else:
        print("PASS")


def main():
    step = 0
    config = CarConfig()
    while True:
        show_menu(step)
        buf = input("INPUT > ").strip()

        if buf == "exit":
            print("바이바이")
            break

        try:
            ans = int(buf)
        except ValueError:
            print("ERROR :: 숫자만 입력 가능")
            delay(800)
            continue

        if not is_valid_range(step, ans):
            print(RANGE_ERROR_MESSAGES[step])
            delay(800)
            continue

        if ans == 0:
            if step == 4:
                step = 0
            elif step > 0:
                step = step - 1
            continue

        if step == 0:
            select_car_type(config, ans)
            delay(800)
            step = 1
        elif step == 1:
            select_engine(config, ans)
            delay(800)
            step = 2
        elif step == 2:
            select_brake(config, ans)
            delay(800)
            step = 3
        elif step == 3:
            select_steering(config, ans)
            delay(800)
            step = 4
        elif step == 4:
            if ans == 1:
                run_produced_car(config)
                delay(2000)
            elif ans == 2:
                print("Test...")
                delay(1500)
                test_produced_car(config)
                delay(2000)


if __name__ == "__main__":
    main()
