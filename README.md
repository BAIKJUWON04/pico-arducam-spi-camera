# Arducam Mini 2MP Plus × Raspberry Pi Pico 영상 수신

> 2024년 산학협력 프로젝트에서 끝내 해결하지 못했던 카메라 영상 수신 문제를 2026년에 다시 시도해 해결한 기록입니다.
> 공식 예제([ArduCAM/PICO_SPI_CAM](https://github.com/ArduCAM/PICO_SPI_CAM))의 CircuitPython 코드를 분석해 수정한 내용을 함께 정리했습니다.

| 항목 | 내용 |
|---|---|
| 하드웨어 | Raspberry Pi Pico, Arducam Mini 2MP Plus (OV2640, SPI + I²C) |
| 펌웨어 | CircuitPython |
| PC 환경 | Windows, Thonny, Arducam HostApp |
| 2024년 결과 | `SPI interface OK`까지 확인. HostApp에서 영상을 받지 못하고 프로젝트 종료 |
| 2026년 결과 | 예제 코드 수정 후 HostApp에서 영상 수신 성공 |
| 수정 코드 | [`src/code.py`](src/code.py) (원본: [`src/original/`](src/original/)) |

---

## 1. 프로젝트 배경

2024년 3월부터 12월까지 컴퓨터교육과 산학협력 프로젝트 **「식물의 생장 자동 측정 기술」**에 참여했습니다.
사람이 계측기로 식물 크기를 일일이 재는 대신, 카메라 영상과 ArUco 마커를 기준으로 크기를 자동 측정하는 것이 목표였습니다.

![2024 프로젝트 포스터](images/2024_poster.jpg)

**제 담당 범위:** Raspberry Pi Pico에 Arducam SPI 카메라를 연결해 영상을 받아오는 부분이었습니다.
포스터에 실린 OpenCV/ArUco 기반 크기 측정과 YOLOv8 실험은 다른 팀원이 담당했으며, 이 저장소의 범위에는 포함되지 않습니다.

---

## 2. 2024년: 어디서 막혔나

| 시기 | 진행 내용 |
|---|---|
| 2024.04 | Arducam 공식 라이브러리에 Pico용 Arduino IDE 예제가 없다는 것을 확인. 대안으로 `PICO_SPI_CAM`과 `RPI-Pico-Cam` 저장소를 조사 |
| 2024.04 | 사용하던 Pico Plus 확장 보드의 GPIO가 부저와 겹쳐 카메라와 함께 쓸 수 없는 문제를 발견. 보드를 분리해서 쓰기로 함 |
| 2024.05 | Arduino IDE에서 Raspberry Pi(Linux)용 예제를 Pico 보드로 컴파일하다 `wiringPiI2C.h: No such file or directory` 오류 발생 |
| 2024.10 | Pico W를 웹서버로 동작시켜 브라우저로 영상을 보는 방식을 조사하고 시도 |
| 2024.12 | 프로젝트 종료. 카메라 영상 수신은 완성하지 못함 |

![2024 주간 보고서](images/2024_weekly_report.jpg)
*2024년 4월 주간 보고서: 조사한 라이브러리와 사용 환경*

![Arduino IDE 컴파일 오류](images/2024_arduino_ide_wiringpi_error.jpg)
*Arduino IDE 컴파일 오류. `wiringPi`는 Raspberry Pi(Linux) 전용 라이브러리라 RP2040 보드에서는 빌드할 수 없습니다. 플랫폼이 다른 예제를 그대로 가져다 쓴 것이 원인이었습니다.*

![배선 메모](images/2024_wiring_note.jpg)
*손으로 정리한 배선 메모와 Wi-Fi 스트리밍 구상 (두 번째 `MOSI`는 `MISO`를 잘못 쓴 것)*

### 막혔던 지점

CircuitPython 예제로 카메라 초기화(`CameraType is OV2640`, `SPI interface OK`)까지는 성공했습니다.
하지만 PC의 HostApp에서 포트를 열면 `Camera Open Failure, Please check that the port number is correct` 메시지가 반복되었습니다.
당시에는 메시지만 보고 포트 번호나 배선 문제라고 판단했고, 예제 코드 자체는 확인하지 않았습니다.

| Pico 쪽 초기화 성공 | HostApp 연결 실패 |
|---|---|
| ![Thonny SPI OK](images/thonny_spi_interface_ok.jpg) | ![HostApp 실패](images/hostapp_camera_open_failure.jpg) |

---

## 3. 2026년: 재시도

### 3-1. 배선

| 카메라 핀 | Pico GPIO | Pico 물리 핀 (USB가 위일 때) |
|---|---|---|
| SCK | GP2 | 4번 (왼쪽) |
| MOSI | GP3 | 5번 (왼쪽) |
| MISO | GP4 | 6번 (왼쪽) |
| CS | GP5 | 7번 (왼쪽) |
| SDA | GP8 | 11번 (왼쪽) |
| SCL | GP9 | 12번 (왼쪽) |
| GND | GND | 3번 (왼쪽) |
| VCC | 3V3(OUT) | 36번 (오른쪽) |

예제 코드(`Arducam.py`)에 정의된 핀도 이 표와 같습니다.

```python
self.SPI_CS = digitalio.DigitalInOut(board.GP5)
self.spi = busio.SPI(clock=board.GP2, MOSI=board.GP3, MISO=board.GP4)
self.i2c = bitbangio.I2C(scl=board.GP9, sda=board.GP8, frequency=1000000)
```

> Arducam이 공개한 배선도에는 USB to TTL 모듈도 함께 나와 있는데, 이 모듈은 다른 예제(UART 출력)용입니다.
> 이 예제는 Pico의 USB 포트 하나로 전원과 데이터를 모두 처리하므로 USB to TTL 모듈이 필요 없습니다.

![브레드보드 구성](images/setup_breadboard.jpg)

### 3-2. 문제 해결 과정

| # | 증상 | 원인 | 조치 |
|---|---|---|---|
| 1 | `ImportError: no module named 'OV5642_reg'` | 2MP 모듈만 쓰더라도 `Arducam.py`가 `OV2640_reg`와 `OV5642_reg`를 **둘 다** import함 | 두 레지스터 파일을 모두 Pico에 복사 |
| 2 | `OSError: [Errno 19] No such device` (`iic_write`) | I²C로 센서에 신호를 보냈지만 응답(ACK)이 없음. 배선이나 접촉 문제 | 브레드보드 배선을 핀 순서대로 다시 연결. 이후 `SPI interface OK` 확인 |
| 3 | `KeyboardInterrupt` (`__init__`) | 이전 실행이 끝나지 않은 상태에서 다시 실행해, Thonny가 실행을 강제로 중단함 | USB를 다시 연결해 초기화한 뒤 한 번만 실행 |
| 4 | HostApp에서 COM5를 Open하면 프로그램이 종료됨 | COM5는 Thonny가 쓰고 있는 콘솔 포트였음 | `boot.py`가 만드는 데이터 포트(COM6)를 선택 |
| 5 | COM6 연결 후 `Camera Open Failure` 반복 | **예제 코드 문제** (아래 4장에서 설명) | 코드 수정 |

포트 구조는 다음과 같습니다. `boot.py`를 넣으면 Pico가 USB 시리얼 포트를 2개 만듭니다.

```
Pico ─USB─┬─ 콘솔 포트(COM5) ── Thonny (print 출력, 코드 실행)
          └─ 데이터 포트(COM6) ── HostApp (명령 수신, JPEG 전송)
```

두 포트가 분리되어 있어서 **Thonny로 진단 출력을 보면서 동시에 HostApp을 연결**할 수 있습니다. 이 구조를 이용해 HostApp이 보내는 명령을 Pico 쪽에서 확인했습니다.

---

## 4. 코드 수정 내용

CircuitPython 예제와, HostApp을 기준으로 작성된 C 예제(`C/Examples/Arducam_MINI_2MP_Plus_Videostreaming`)를 비교해 다음 차이를 찾았습니다.

### ① 명령을 1바이트씩 읽도록 수정

```python
# 원본
if usb_cdc.data.in_waiting > 0:
    value_command = usb_cdc.data.read()          # 읽을 크기를 지정하지 않음
...
value = int.from_bytes(value_command, "big")
```

```python
# 수정
usb_cdc.data.timeout = 0
...
if usb_cdc.data.in_waiting > 0:
    value = usb_cdc.data.read(1)[0]              # 명령은 항상 1바이트
```

HostApp의 명령은 모두 1바이트입니다(예: `0x00` 해상도 160x120, `0x10` 사진 촬영, `0x20` 스트리밍 시작).
원본처럼 크기를 지정하지 않고 읽으면, 명령 두 개가 연달아 들어왔을 때 한 번에 읽힐 수 있습니다. 그러면 `int.from_bytes`가 `0x0010` 같은 엉뚱한 값을 만들어 어떤 분기에도 걸리지 않습니다.
또 `timeout`을 0으로 지정해, 명령을 읽을 때 대기 시간이 생기지 않게 했습니다.

### ② ACK 응답 추가

C 예제는 명령을 처리할 때마다 `ACK CMD ... END` 형식의 문자열을 PC로 보내지만, CircuitPython 예제에는 이 응답이 없습니다.
HostApp이 C 펌웨어를 기준으로 만들어졌다고 보고, 같은 형식의 응답을 추가했습니다.

```python
def send_ack(msg):
    usb_cdc.data.write(("ACK CMD " + msg + " END").encode())

if value <= 8:
    mycam.OV2640_set_JPEG_size(SIZE_CODES[value])
    send_ack("switch to OV2640_" + SIZE_NAMES[value])
elif value == 0x10:
    ...
    send_ack("CAM start single shoot.")
...
if mycam.get_bit(ARDUCHIP_TRIG, CAP_DONE_MASK) != 0:
    send_ack("CAM Capture Done.")                # 이미지 데이터 전송 직전
    read_fifo_burst()
```

### ③ 마지막 데이터 조각 크기 수정

```python
# 원본: 마지막 조각을 count 바이트만 읽고, 버퍼 128바이트 전체를 전송
mycam.spi.readinto(buffer, start=0, end=count)
usb_cdc.data.write(buffer)
```

```python
# 수정: 남은 바이트만 전송
while remaining > 0:
    n = once_number if remaining >= once_number else remaining
    mycam.spi.readinto(buffer, start=0, end=n)
    usb_cdc.data.write(view[:n])
    remaining -= n
```

원본 코드는 JPEG 데이터 뒤에 이전 버퍼에 남아 있던 쓰레기 데이터를 최대 127바이트까지 붙여서 보냈습니다.

### ④ FIFO 길이 검사

C 예제처럼, FIFO 길이가 0이거나 최대치(`0x5FFFF`, 384KB) 이상이면 전송하지 않고 `Size is 0.` 또는 `Over size.` 응답을 보냅니다.

전체 비교는 [`docs/changes.diff`](docs/changes.diff)에 있습니다.

### 결과

수정한 코드를 Thonny로 실행해 `SPI interface OK`를 확인한 뒤, HostApp에서 COM6을 열어 영상 수신에 성공했습니다.

<!-- TODO: HostApp 영상 수신 성공 화면을 images/2026_hostapp_success.png로 추가 -->

---

## 5. 한계와 남은 과제

- **어떤 수정이 결정적이었는지는 따로 검증하지 않았습니다.** ①~④를 한꺼번에 적용한 뒤 성공했기 때문에, 각 수정을 하나씩 되돌려 보는 검증이 필요합니다.
- **자동 실행 방식은 아직 확인하지 않았습니다.** 성공한 것은 Thonny에서 실행한 경우입니다. `code.py` 자동 실행(Thonny 없이)에서도 같은 결과가 나오는지는 따로 확인해야 합니다.
- **전송 속도:** CircuitPython에서 128바이트씩 읽어 USB로 보내는 구조라 해상도를 높이면 프레임 속도가 크게 떨어집니다. 부드러운 영상이 필요하면 C(Pico SDK) 버전이 적합합니다.
- **2024년 원래 목표:** Pico W 웹 스트리밍과 식물 측정 시스템 연동은 이번 범위에 포함하지 않았습니다.

## 6. 배운 점

- 에러 메시지가 원인을 정확히 말해 주지 않을 수 있습니다. `Please check that the port number is correct`라는 메시지와 달리 포트는 맞았고, 실제 원인은 펌웨어와 PC 프로그램 사이의 통신 형식 차이였습니다.
- 같은 저장소 안에서도 언어별 예제의 완성도가 다를 수 있습니다. 동작이 보장된 쪽(C 예제)과 비교하는 것이 원인을 찾는 데 가장 효과적이었습니다.
- 콘솔 포트와 데이터 포트를 분리하면 통신을 방해하지 않고 장치 내부 상태를 관찰할 수 있습니다.
- 2024년의 Arduino IDE 오류는 다른 플랫폼(Raspberry Pi Linux)용 예제를 그대로 가져다 쓴 것이 원인이었습니다. 예제가 어떤 플랫폼을 기준으로 작성되었는지 먼저 확인해야 합니다.

---

## 7. 저장소 구조

```
.
├── README.md                     # 이 문서
├── src/
│   ├── code.py                   # 수정한 예제 (Pico의 CIRCUITPY 드라이브에 복사)
│   └── original/
│       └── ArduCAM_Mini_2MP_Plus_VideoStreaming.py   # 원본 예제
├── docs/
│   ├── PICO_SPI_CAM_guide_ko.md  # 원본 저장소 사용법 한국어 번역 + 실제 적용 시 보완 사항
│   └── changes.diff              # 원본과 수정본 비교
└── images/                       # 진행 사진
```

실행 방법은 [`docs/PICO_SPI_CAM_guide_ko.md`](docs/PICO_SPI_CAM_guide_ko.md)를 참고하세요.

## 8. 출처 및 라이선스

- 원본 코드: [ArduCAM/PICO_SPI_CAM](https://github.com/ArduCAM/PICO_SPI_CAM), ISC License, Copyright (c) 2020 The6P4C
- `src/code.py`는 원본 `Python/ArduCAM_Mini_2MP_Plus_VideoStreaming.py`를 수정한 파일입니다. 실행하려면 원본 저장소의 `Arducam.py`, `OV2640_reg.py`, `OV5642_reg.py`, `boot.py`가 필요합니다.
- 모듈 핀 정보: [Arducam Shield Mini 2MP Plus 문서](https://docs.arducam.com/Arduino-SPI-camera/Legacy-SPI-camera/2MP-Plus/)
