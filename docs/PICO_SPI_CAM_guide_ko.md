# PICO_SPI_CAM 사용 가이드 (한국어)

> [ArduCAM/PICO_SPI_CAM](https://github.com/ArduCAM/PICO_SPI_CAM) README의 내용을 한국어로 옮기고, 실제로 적용하면서 확인한 보완 사항을 **💡 적용 메모**로 덧붙였습니다.
> 원문과 다를 수 있으니 정확한 내용은 원본 저장소를 확인하세요.

## 개요

Raspberry Pi Pico로 Arducam Mini SPI 카메라(2MP Plus / 5MP Plus)를 구동하는 예제입니다. C와 Python(CircuitPython) 두 가지 방법을 제공하며, PC에서 영상을 확인하는 전용 프로그램(HostApp)과 함께 사용합니다.

## 1. 드라이버 받기

```bash
git clone https://github.com/ArduCAM/PICO_SPI_CAM.git
```

> 💡 **적용 메모:** Git이 없으면 GitHub 페이지의 **Code → Download ZIP**으로 받아도 됩니다.

### 저장소 구성

| 폴더 | 내용 |
|---|---|
| `C/` | Pico SDK용 드라이버(`ArduCAM/`)와 예제(`Examples/`) |
| `Python/` | CircuitPython용 드라이버(`Arducam.py`), 레지스터 설정(`OV2640_reg.py`, `OV5642_reg.py`), 예제, `boot.py` |
| `HostApp/` | Windows용 영상 확인 프로그램 `HostApp.exe` |

## 2. 배선

| 카메라 | CS | MOSI | MISO | SCK | GND | VCC | SDA | SCL |
|---|---|---|---|---|---|---|---|---|
| Pico | GP5 | GP3 | GP4 | GP2 | GND | 3V3 | GP8 | GP9 |

> 💡 **적용 메모**
> - GP 번호는 물리 핀 번호와 다릅니다. SDA(GP8)는 **11번**, SCL(GP9)은 **12번** 핀입니다.
> - VCC는 **36번 3V3(OUT)** 핀에 연결합니다. 37번(3V3_EN)에 연결하면 안 됩니다.
> - 브레드보드를 쓸 때는 Pico가 가운데 홈을 걸치도록 꽂아야 좌우 핀이 합선되지 않습니다.

## 3. C 언어로 사용하기

1. Raspberry Pi 공식 문서(*Getting started with Raspberry Pi Pico*)를 참고해 Pico C/C++ 개발 환경을 구축합니다.
2. 기본 예제(`Arducam_MINI_2MP_Plus_Videostreaming`)를 빌드합니다.
   ```bash
   cd PICO_SPI_CAM/C
   mkdir build
   cd build
   cmake ..
   make
   ```
3. 만들어진 `.uf2` 파일을 Pico에 복사해 실행합니다. BOOTSEL 버튼을 누른 채 USB를 연결하면 Pico가 드라이브로 잡힙니다.
4. PC에서 HostApp을 열고 포트, 보드레이트, 카메라 모델을 설정한 뒤 캡처 버튼을 누릅니다.

> 💡 **적용 메모:** Windows에서는 VS Code의 **Raspberry Pi Pico** 확장을 쓰면 SDK, 컴파일러, CMake를 한 번에 설치할 수 있습니다. 다만 이 저장소는 오래되어 최신 SDK에서는 빌드 설정을 수정해야 할 수 있습니다(미검증).

## 4. Python(CircuitPython)으로 사용하기

원문 기준 개발 환경은 Windows입니다.

1. Pico에 CircuitPython을 설치하고, 편집기로 Thonny를 설치합니다.
2. `PICO_SPI_CAM/Python/` 폴더에서 **`boot.py`를 뺀 나머지 파일**을 Pico에 복사합니다.
3. Thonny에서 인터프리터(CircuitPython)와 포트를 선택합니다.
4. `boot.py`를 Pico에 복사하고 재시작합니다. 장치 관리자에서 새로 생긴 USB 포트 번호를 확인하고, 이 포트로 통신합니다.
5. Thonny에서 카메라 예제를 열고 실행합니다. 정상이면 카메라 종류(예: `OV2640`)와 `SPI interface OK`가 출력됩니다.
6. PC에서 `HostApp` 폴더의 `hostapp.exe`를 실행하고, USB 포트를 선택한 뒤 **Image**를 누릅니다.

> 💡 **적용 메모**
> - **레지스터 파일은 둘 다 필요합니다.** 2MP 모듈만 쓰더라도 `Arducam.py`가 `OV2640_reg`와 `OV5642_reg`를 모두 import합니다. 하나라도 빠지면 `ImportError`가 납니다.
> - `boot.py`를 넣으면 COM 포트가 2개 생깁니다. **Thonny가 쓰는 콘솔 포트는 HostApp에서 선택하면 안 됩니다.** 선택하면 HostApp이 종료될 수 있습니다. HostApp에는 다른 번호인 데이터 포트를 선택합니다.
> - 예제는 `SPI interface OK`를 출력한 뒤 출력 없이 명령을 기다립니다. 멈춘 것이 아니라 정상 상태입니다.
> - 원본 Python 예제로는 HostApp에서 `Camera Open Failure`가 반복될 수 있습니다. 원인 분석과 수정 코드는 [README의 4장](../README.md#4-코드-수정-내용)과 [`src/code.py`](../src/code.py)에 정리했습니다.
> - Thonny 없이 자동 실행하려면 예제 파일 이름을 `code.py`로 바꿉니다.

## 5. 자주 만나는 오류

| 오류 | 원인 | 해결 |
|---|---|---|
| `ImportError: no module named 'OV5642_reg'` | 레지스터 파일 누락 | `OV2640_reg.py`, `OV5642_reg.py` 둘 다 복사 |
| `OSError: [Errno 19] No such device` | I²C 응답 없음 (SDA, SCL, 전원, GND 문제) | 배선 재확인. I²C 스캔 결과가 `0x30`이면 OV2640, `0x3c`면 OV5642 |
| `Can't find OV2640 module` 반복 | 센서 ID 불일치 | 모듈 모델 확인 (5MP 모듈이면 5MP 예제 사용) |
| `'NoneType' object has no attribute 'in_waiting'` | `boot.py` 미적용으로 데이터 포트가 없음 | `boot.py` 복사 후 USB 재연결 |
| HostApp에서 Open하면 종료됨 | 다른 프로그램이 쓰는 포트를 선택함 | 데이터 포트 선택 |
| HostApp `Camera Open Failure` 반복 | 원본 Python 예제와 HostApp의 통신 형식 차이 | `src/code.py` 사용 |

### I²C 스캔 코드

```python
import board
import busio

i2c = busio.I2C(board.GP9, board.GP8)   # SCL, SDA
while not i2c.try_lock():
    pass
print("발견된 주소:", [hex(a) for a in i2c.scan()])
i2c.unlock()
i2c.deinit()
```

## HostApp 명령 표 (C 예제 기준)

| 명령 | 동작 | 응답 |
|---|---|---|
| `0x00`~`0x08` | JPEG 해상도 설정 (160x120 ~ 1600x1200) | `ACK CMD switch to OV2640_<크기> END` |
| `0x10` | 사진 한 장 촬영 | `ACK CMD CAM start single shoot. END` |
| `0x11` | JPEG 포맷으로 설정 후 재초기화 | 없음 |
| `0x20` | 영상 스트리밍 시작 | `ACK CMD CAM start video streaming. END` |
| `0x21` | 영상 스트리밍 정지 | `ACK CMD CAM stop video streaming. END` |
| `0x40`~`0x44` | 조명 모드 (Auto, Sunny, Cloudy, Office, Home) | `ACK CMD Set to <모드> END` |
| `0x50`~`0x54` | 채도 (+2 ~ -2) | `ACK CMD Set to <값> END` |
| `0x60`~`0x64` | 밝기 (+2 ~ -2) | `ACK CMD Set to <값> END` |
| `0x70`~`0x74` | 대비 (+2 ~ -2) | `ACK CMD Set to <값> END` |
| `0x80`~`0x87` | 특수 효과 (Antique, Bluish, Greenish, Reddish, BW, Negative, BWnegative, Normal) | `ACK CMD Set to <효과> END` |

촬영이 끝나면 C 예제는 이미지 데이터 앞에 `ACK CMD CAM Capture Done. END`를 먼저 보냅니다.
