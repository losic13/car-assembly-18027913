# assemble.py

터미널에서 동작하는 자동차 조립 시뮬레이터입니다. 사용자가 차량 타입 → 엔진 → 제동장치 → 조향장치를 순서대로 선택하면, 부품 조합의 호환성을 검증한 뒤 자동차를 **RUN**(실행)하거나 **TEST**(검증)할 수 있습니다.

## 실행 방법

```bash
python assemble.py
```

각 단계에서 번호를 입력하고, `exit`을 입력하면 프로그램이 종료됩니다.

## 진행 단계 (state machine)

`main()`은 `step` 값(0~4)으로 현재 어떤 부품을 선택 중인지 관리하는 상태 머신입니다. (`assemble.py:206-261`)

| step | 의미 | 선택지 | 0 입력 시 |
|------|------|--------|-----------|
| 0 | 차량 타입 | 1 Sedan, 2 SUV, 3 Truck | 불가 (`is_valid_range`가 0을 거부, 뒤로갈 첫 화면이 없음) |
| 1 | 엔진 | 1 GM, 2 TOYOTA, 3 WIA, 4 고장난 엔진 | step 0으로 이동 |
| 2 | 제동장치 | 1 MANDO, 2 CONTINENTAL, 3 BOSCH | step 1로 이동 |
| 3 | 조향장치 | 1 BOSCH, 2 MOBIS | step 2로 이동 |
| 4 | 완료 | 1 RUN, 2 Test | step 0으로 이동 (처음 화면) |

각 단계의 유효 범위 검사는 `is_valid_range(step, ans)`가 먼저 수행하고, 그 다음 `ans == 0` 여부로 "뒤로가기/처음으로" 이동을 처리합니다(`assemble.py:223-232`). step 0에서만 0이 유효 범위 밖(`ans < 1 or ans > 3`)이라 뒤로가기가 없습니다.

선택 결과는 전역 변수 `q0`(차량 타입), `q1`(엔진), `q2`(제동장치), `q3`(조향장치)에 저장됩니다(`select_car_type`, `select_engine`, `select_brake`, `select_steering`).

## 호환성 규칙 (`is_valid_check`, `assemble.py:142-153`)

다음 조합은 호환 불가로 처리됩니다.

- Sedan(`q0==SEDAN`) + Continental 제동장치(`q2==CONTINENTAL`)
- SUV(`q0==SUV`) + TOYOTA 엔진(`q1==TOYOTA`)
- Truck(`q0==TRUCK`) + WIA 엔진(`q1==WIA`)
- Truck(`q0==TRUCK`) + MANDO 제동장치(`q2==MANDO`)
- BOSCH 제동장치(`q2==BOSCH_B`) + BOSCH가 아닌 조향장치(`q3!=BOSCH_S`)

이 5가지 규칙은 `is_valid_check()`와 `test_produced_car()` 두 곳에 **동일한 조건으로 중복 구현**되어 있다 (하나만 고치면 다른 하나가 어긋날 수 있음, `assemble.py:142-153` vs `192-204`).

## RUN vs TEST — 동작 차이 (주의)

두 기능 모두 완성 화면(step 4)에서 선택 가능하지만 검사 범위가 다르다.

| 항목 | RUN (`run_produced_car`, `assemble.py:155-190`) | TEST (`test_produced_car`, `assemble.py:192-204`) |
|------|---|---|
| 위 5가지 호환성 규칙 검사 | O | O |
| 고장난 엔진(`q1 == 4`) 검사 | **O** — "엔진이 고장나있습니다. 자동차가 움직이지 않습니다." 출력 후 종료 | **X — 검사하지 않음** |
| 성공 시 출력 | 선택된 부품 구성 전체 출력 + "자동차가 동작됩니다." | "PASS" |
| 실패 시 출력 | "자동차가 동작되지 않습니다" (사유 미출력) | "FAIL" + 구체적 실패 사유 |

**핵심 불일치**: 엔진을 "고장난 엔진"(4번)으로 선택한 경우, RUN은 고장을 감지해 차량이 동작하지 않는다고 표시하지만, TEST는 이 조건을 전혀 검사하지 않으므로 다른 조합이 유효하면 **PASS를 출력한다**. 즉 "TEST를 통과했다"는 것이 "RUN이 성공한다"를 보장하지 않는다.

## 유틸리티 함수

- `is_valid_range(step, ans)` (`assemble.py:79-100`): 현재 step에서 입력값이 허용 범위인지 검사하고, 범위를 벗어나면 에러 메시지를 출력 후 `False`를 반환한다. 범위를 벗어나면 `main()`은 값을 반영하지 않고 같은 step을 재입력받는다.
- `delay(ms)` (`assemble.py:33-35`): 밀리초 단위로 대기(`time.sleep`). 화면 전환 전 메시지를 잠깐 보여주는 용도.
- `clear()` (`assemble.py:37-39`) / `show_menu(step)` (`assemble.py:41-77`): ANSI 이스케이프로 화면을 지우고 현재 step에 맞는 메뉴를 출력.
