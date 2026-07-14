# assemble.py 리팩토링 계획

> 이 문서는 계획 검토용입니다. 승인 전까지 코드/테스트는 작성하지 않습니다.

## 0. 참고사항 (Explore 중 발견)

`__pycache__/` 안에 `assemble_core.cpython-*.pyc`, `test_assemble_core.cpython-*-pytest-*.pyc` 캐시가 남아있으나,
대응하는 `assemble_core.py` / `test_assemble_core.py` 소스 파일은 존재하지 않고 git 이력에도 없습니다.
이전 작업(다른 세션/환경)에서 생성되었다가 커밋되지 않은 흔적으로 보이며, 이번 작업에 영향은 없습니다.
(정리가 필요하면 `__pycache__/` 삭제 여부는 별도로 확인 후 처리)

## 1. 현재 문제 (POLICY.md 기준)

1. **전역 변수 기반 상태(`q0~q3`)** — 모듈 전역에 상태를 저장해 테스트 시 격리가 어렵고, 함수 간 암묵적 의존성이 큼.
2. **호환성 규칙 중복 구현** — 동일한 5가지 규칙이 `is_valid_check()`와 `test_produced_car()`에 각각 하드코딩되어 있어, 하나만 수정하면 둘이 어긋날 위험.
3. **RUN/TEST 불일치 버그** — `test_produced_car()`는 "고장난 엔진(`q1==4`)" 여부를 검사하지 않아, TEST가 PASS를 출력해도 실제 RUN은 "엔진 고장"으로 동작하지 않을 수 있음.
4. **I/O와 로직이 뒤섞임** — `input()`/`print()`/`time.sleep()`이 검증·판정 로직과 같은 함수/모듈에 있어 단위 테스트가 사실상 불가능(현재 테스트 코드 없음).

## 2. 리팩토링 목표

- 부품 호환성 판정 로직을 **한 곳에서만** 정의하고, RUN·TEST 양쪽이 그 결과를 그대로 사용하도록 통일.
- **버그 수정**: TEST도 "고장난 엔진" 상태를 판정에 포함시켜, "TEST 통과 ⇔ RUN 성공"이 항상 성립하도록 함. (동작 변경사항이므로 아래 3-3에 명시)
- 순수 로직(검증/판정)과 CLI I/O(입력 루프, 화면 출력, `time.sleep`)를 분리해서, 로직만 별도로 단위 테스트 가능하게 함.
- 사용자에게 보이는 메뉴 흐름·문구·`step` 상태 머신 동작은 (버그 수정 항목 제외) 그대로 유지.

## 3. 설계안

### 3-1. 파일 구조 (제안)

```
python/
  assemble_core.py   # 순수 로직: CarConfig, 호환성 규칙, 판정 함수 (I/O 없음)
  assemble.py         # CLI 진입점: 메뉴 출력, input() 루프, assemble_core 호출
  test_assemble_core.py  # pytest 단위 테스트 (assemble_core만 대상)
```

CLI(`assemble.py`)는 얇게 유지하고, 테스트 대상은 `assemble_core.py`로 한정합니다.
(CLI 루프 자체는 `input()`에 의존하므로 이번 범위에서는 단위 테스트 대상에서 제외 — 필요하면 별도 논의)

### 3-2. 상태 표현

전역 변수 `q0~q3` 대신 `assemble_core.py`에 아래와 같은 `dataclass`를 둡니다.

```python
@dataclass
class CarConfig:
    car_type: int | None = None   # SEDAN / SUV / TRUCK
    engine: int | None = None      # GM / TOYOTA / WIA / BROKEN
    brake: int | None = None       # MANDO / CONTINENTAL / BOSCH_B
    steering: int | None = None    # BOSCH_S / MOBIS
```

`assemble.py`의 `main()`은 전역 `q0~q3` 대신 `CarConfig` 인스턴스 하나를 들고 `select_*` 대신 필드에 직접 대입(또는 기존 `select_*` 함수를 유지하되 `config`를 인자로 받도록 변경)합니다.

### 3-3. 호환성 판정 통합 (버그 수정 지점)

`is_valid_check()`와 `test_produced_car()`의 5개 규칙 + "고장난 엔진" 규칙을 하나의 함수로 합칩니다.

```python
def check_compatibility(config: CarConfig) -> list[str]:
    """위반된 규칙의 실패 사유 문자열 리스트를 반환. 비어있으면 문제 없음."""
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
    if config.engine == BROKEN_ENGINE:  # 기존 4번 값에 이름 부여 (신규 상수)
        reasons.append("엔진이 고장나있습니다")
    return reasons
```

- `run_produced_car()`는 `reasons`가 있으면 실패 처리(현재처럼 "고장난 엔진"과 "그 외 비호환"의 출력 문구 차이는 `reasons` 내용으로 분기해 유지 가능).
- `test_produced_car()`는 `reasons`가 비어있으면 `PASS`, 있으면 `FAIL` + 사유 전체 출력(현재는 첫 번째 사유만 출력하는 구조였는데, 통합 후에는 여러 사유가 동시에 나올 수 있음 — 예: Truck+WIA+Mando 조합. 전부 출력할지 첫 번째만 출력할지는 확인 필요, 기본은 전체 출력 제안).

**동작 변화 요약**
| 상황 | 기존 TEST | 변경 후 TEST |
|---|---|---|
| 고장난 엔진만 있고 나머지 호환 | PASS | FAIL (엔진이 고장나있습니다) |
| 고장난 엔진 + 다른 비호환 규칙 동시 위반 | FAIL(다른 규칙 사유만) | FAIL(해당 사유 전부 또는 대표 1개 — 결정 필요) |

### 3-4. 입력 범위 검증(`is_valid_range`)

로직상 버그는 없어 보이므로 함수 자체는 유지하되, `assemble_core.py`로 옮겨 순수 함수로 두고 테스트 대상에 포함합니다.

## 4. 테스트 계획 (pytest, `test_assemble_core.py`)

- `is_valid_range(step, ans)`
  - 각 step(0~4)별 정상 범위 값 → `True`
  - 각 step별 범위 밖 값(음수, 초과) → `False`
- `check_compatibility(config)`
  - 완전 호환 조합(정상 케이스 1개 이상) → 빈 리스트
  - 5가지 기존 규칙 각각 단독 위반 → 해당 사유 1개 포함
  - **고장난 엔진 단독** → 사유 포함 (버그 수정 검증의 핵심 케이스)
  - 2개 이상 규칙 동시 위반 → 다중 사유 반환 확인
- RUN/TEST 결과 일관성 회귀 테스트
  - 동일 `CarConfig`에 대해 "호환성 위반 여부"가 RUN 경로와 TEST 경로에서 동일한 `check_compatibility` 결과를 사용함을 확인 (같은 함수 호출이므로 사실상 구조적으로 보장되지만, 명시적 케이스로 남김)

CLI(`assemble.py`)의 `input()` 루프 자체는 이번 테스트 범위에서 제외(필요 시 추후 논의).

## 5. 액션 단계 (승인 후 진행 예정)

1. `assemble_core.py` 생성: 상수, `CarConfig`, `is_valid_range`, `check_compatibility` 이동/구현
2. `test_assemble_core.py` 작성 (pytest)
3. `assemble.py`를 `assemble_core.py` 사용하도록 리팩토링 (메뉴/입력 루프만 남김), 기존 `select_*`/`run_produced_car`/`test_produced_car`는 `config` 갱신 + `check_compatibility` 결과 출력으로 축소
4. `pytest` 실행해 전체 테스트 통과 확인
5. 수동으로 `python assemble.py` 실행해 기존 메뉴 흐름(정상 진행, 뒤로가기, 범위 밖 입력, exit) 회귀 확인 + "고장난 엔진 TEST 시 FAIL로 바뀜" 확인

## 6. 커밋 계획

- 1개 커밋으로 진행 제안: "Refactor assemble.py: extract core logic, unify compatibility rules, fix RUN/TEST engine-failure mismatch"
- (원하시면 로직 분리 커밋과 버그 수정 커밋을 분리하는 2커밋 구성도 가능 — 리뷰 시 알려주세요)

---

**리뷰 결과 (확정)**
- 다중 사유 동시 출력: **전체 출력** 방식 채택
- 파일 분리(`assemble_core.py` + `assemble.py` + `test_assemble_core.py`) 구조: **승인**
- 테스트 프레임워크: **pytest**
- 커밋 구성: **2개로 분리**
  1. 구조 리팩토링 커밋 — 전역변수 → `CarConfig`, 로직/I·O 분리, 파일 분리, 테스트 추가 (동작은 기존과 동일하게 유지, 버그는 아직 그대로)
  2. 버그 수정 커밋 — `check_compatibility`에 "고장난 엔진" 규칙 포함시켜 RUN/TEST 불일치 수정 + 이를 검증하는 테스트 케이스 추가

이 순서로 진행하면 1번 커밋은 순수 리팩토링(동작 무변경)이라 리뷰/되돌리기가 쉽고, 2번 커밋에서 버그 수정만 별도로 확인 가능.
