# Arducam Mini 2MP Plus × Raspberry Pi Pico 영상 수신

> 2024년 산학협력 프로젝트에서 담당했지만 끝내 완성하지 못한 카메라 영상 수신을, 2026년에 다시 시도해 해결한 과정을 정리한 기록입니다.
> 2024년 부분은 당시 프로젝트 단체 대화방과 주간 보고서, 2026년 부분은 재시도 당일의 작업 기록을 바탕으로 작성했습니다.

| 항목 | 내용 |
|---|---|
| 하드웨어 | Raspberry Pi Pico, Arducam Mini 2MP Plus (OV2640, SPI + I²C) |
| 펌웨어 / 도구 | CircuitPython, Thonny, Arducam HostApp (Windows) |
| 참고 저장소 | [ArduCAM/PICO_SPI_CAM](https://github.com/ArduCAM/PICO_SPI_CAM) |
| 2024년 결과 | 카메라 초기화(`SPI interface OK`)까지 확인. PC에서 영상을 받지 못한 채 프로젝트 종료 |
| 2026년 결과 | 공식 예제 코드의 통신 처리를 수정해 HostApp에서 영상 수신 성공 |
| 수정 코드 | [`src/code.py`](src/code.py) (원본: [`src/original/`](src/original/)) |

---

## 1. 프로젝트 배경

2024년 3월부터 12월까지 컴퓨터교육과 산학협력 프로젝트 **「식물의 생장 자동 측정 기술」**에 참여했습니다.
사람이 계측기로 식물 크기를 하나하나 재는 대신, 카메라 영상과 ArUco 마커를 기준으로 크기를 자동으로 측정하는 것이 목표였습니다.

![2024 프로젝트 포스터](images/2024_poster.jpg)

- **제 담당:** Raspberry Pi Pico에 Arducam SPI 카메라를 연결해 영상을 받아오는 부분
- **다른 팀원 담당 (이 저장소 범위 아님):** OpenCV/ArUco 마커를 이용한 크기 측정, 카메라 캘리브레이션, YOLOv8 실험
- **진행 방식:** 매주 회의를 하고, 7월부터는 매주 화요일 단체 대화방에 진행 상황을 보고

---

## 2. 2024년 문제 해결 과정

### 2-1. 전체 흐름

| 시기 | 내용 |
|---|---|
| 2024.03 | 산학협력 프로젝트 신청서 작성 및 제출 |
| 2024.04 | Arducam 공식 라이브러리와 GitHub 예제 조사 (아래 2-2) |
| 2024.05.02 | Arduino IDE로 빌드 시도, 컴파일 오류 (아래 2-3) |
| 2024.05.21 | 지도 교수님께 카메라 연결 참고 자료를 받아 배선 정리 (아래 2-4) |
| 2024 | CircuitPython 예제로 카메라 초기화 성공, HostApp 연결 실패 (아래 2-5) |
| 2024.10.02 | 진행 보고: Pico를 웹서버로 동작시켜 브라우저로 영상을 보는 방식 조사 중 (아래 2-6) |
| 2024.11.27 | 진행 상황 질문에 "아직 진행하지 못함"으로 보고 |
| 2024.12 | 프로젝트 종료. 카메라 영상 수신은 완성하지 못함 |

### 2-2. 문제 ①: Pico용 예제가 없음

- **상황:** Arducam 공식 사이트의 라이브러리는 Arduino UNO와 ESP8266용 예제만 제공하고, Raspberry Pi Pico용 Arduino IDE 예제는 없었습니다.
- **시도:** Arducam 공식 GitHub에서 RP2040 관련 저장소를 찾았습니다.
  - [`PICO_SPI_CAM`](https://github.com/ArduCAM/PICO_SPI_CAM): Windows + SPI + Pico 구성
  - [`RPI-Pico-Cam`](https://github.com/ArduCAM/RPI-Pico-Cam): Raspberry Pi + Pico + USB to TTL 구성 (Linux 기반)
- **추가로 발견한 문제:** 사용하던 Pico Plus 확장 보드의 GPIO가 부저와 겹쳐서, 카메라를 연결하면 부저가 함께 울렸습니다. Pico 보드를 따로 분리해서 사용해 보기로 계획했습니다.

![2024 주간 보고서](images/2024_weekly_report.jpg)
*2024년 4월 주간 보고서: 조사한 저장소와 사용 환경*

### 2-3. 문제 ②: Arduino IDE 컴파일 오류

- **상황:** Arduino IDE에서 보드를 Raspberry Pi Pico로 설정하고 Arducam 예제를 빌드하자 `fatal error: wiringPiI2C.h: No such file or directory` 오류가 발생했습니다.
- **당시 판단:** I²C 라이브러리가 설치되지 않은 문제라고 보고 라이브러리 매니저에서 I²C 관련 라이브러리를 찾아 설치해 봤지만 해결되지 않았습니다.
- **2026년에 다시 본 원인:** `wiringPi`는 Raspberry Pi(Linux)에서 GPIO를 다루는 라이브러리라 RP2040 마이크로컨트롤러에서는 빌드할 수 없습니다. 라이브러리 누락이 아니라, **다른 플랫폼(Raspberry Pi Linux)용 예제를 가져다 쓴 것**이 원인이었습니다.

![Arduino IDE 컴파일 오류](images/2024_arduino_ide_wiringpi_error.jpg)

### 2-4. 배선 정리

교수님께 받은 참고 자료를 바탕으로 배선을 메모로 정리했습니다. 이때 USB to TTL 모듈도 함께 연결했습니다.

![배선 메모](images/2024_wiring_note.jpg)
*손으로 정리한 배선 메모 (두 번째 `MOSI`는 `MISO`를 잘못 쓴 것)*

> **2026년에 확인한 점:** 참고한 배선도에 있던 USB to TTL 모듈은 UART로 출력하는 다른 예제용입니다. `PICO_SPI_CAM` 예제는 Pico의 USB 포트 하나로 전원과 데이터를 모두 처리하므로 이 모듈이 필요 없었습니다.

### 2-5. 문제 ③: HostApp 연결 실패 (2024년에 해결하지 못한 문제)

- **상황:** CircuitPython 예제로 카메라 초기화(`CameraType is OV2640`, `SPI interface OK`)까지는 성공했습니다. 그런데 PC의 HostApp에서 포트를 열면 `Camera Open Failure, Please check that the port number is correct`가 반복되었습니다.
- **당시 판단:** 메시지 그대로 포트 번호나 배선 문제라고 보고 그쪽만 확인했습니다. 예제 코드 자체는 의심하지 않았습니다.
- **결과:** 원인을 찾지 못했습니다.

| Pico 쪽 초기화 성공 | HostApp 연결 실패 |
|---|---|
| ![Thonny SPI OK](images/thonny_spi_interface_ok.jpg) | ![HostApp 실패](images/hostapp_camera_open_failure.jpg) |

### 2-6. 방향 전환 시도: Wi-Fi 스트리밍

USB 연결이 계속 실패하자, 10월부터는 Pico W를 웹서버로 동작시켜 브라우저에서 영상을 보는 방식을 조사했습니다. Arduino IDE의 `WiFi.h`로 로컬에서 접속하고, 포트 포워딩으로 외부에서도 볼 수 있게 하는 구상이었습니다(2-4의 메모 오른쪽 아래). 하지만 카메라에서 영상을 받아오는 단계가 해결되지 않은 상태라 구현까지 가지 못했습니다.

### 2-7. 2024년 회고

- 에러 메시지를 그대로 믿고 포트와 배선만 확인했습니다. 예제 코드나 PC 프로그램과 주고받는 통신 형식을 확인하지 않았습니다.
- 예제가 어떤 플랫폼(Linux인지 마이크로컨트롤러인지)을 기준으로 작성되었는지 확인하지 않고 가져다 썼습니다.
- 핵심 문제가 풀리지 않은 상태에서 방식을 바꾸는 쪽(Wi-Fi 스트리밍)으로 넘어가면서, 원래 문제를 끝까지 파고들지 못했습니다.

---

## 3. 2026년 문제 해결 과정

2026년 11월 29일, 2024년에 쓰던 하드웨어를 다시 꺼내 처음부터 재시도했습니다.

### 3-1. 전체 흐름 (2026.11.29)

| 시각 | 단계 | 결과 |
|---|---|---|
| 22:14 | `PICO_SPI_CAM` 저장소와 배선 확인 | 공식 핀맵 확인 |
| 22:19 | Thonny 설치, CircuitPython 설치 | 완료 |
| 22:33 | 예제 실행 | `ImportError` → 문제 ① |
| 22:34 | 다시 실행 | `OSError: [Errno 19]` → 문제 ② |
| 22:38 | 다시 실행 | `KeyboardInterrupt` → 문제 ③ |
| 22:42 | 배선 재연결 후 실행 | `CameraType is OV2640` / `SPI interface OK` ✅ |
| 22:44 | HostApp에서 COM5 Open | HostApp 종료 → 문제 ④ |
| 22:44 | HostApp에서 COM6 Open | `Camera Open Failure` 반복 → 문제 ⑤ (2024년과 같은 지점) |
| 22:47~22:49 | 예제 코드 수정 | 간헐적으로 `Camera Open Success`, 실패 반복 |
| 22:50 | 진단 출력 추가 후 Thonny로 실행하면서 HostApp 연결 | **영상 수신 성공** ✅ |

### 3-2. 배선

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

예제 코드(`Arducam.py`)에 정의된 핀이 배선도와 같은지도 직접 확인했습니다.

```python
self.SPI_CS = digitalio.DigitalInOut(board.GP5)
self.spi = busio.SPI(clock=board.GP2, MOSI=board.GP3, MISO=board.GP4)
self.i2c = bitbangio.I2C(scl=board.GP9, sda=board.GP8, frequency=1000000)
```

![브레드보드 구성](images/setup_breadboard.jpg)

### 3-3. 문제 ①: `ImportError: no module named 'OV5642_reg'`

- **원인:** 2MP 모듈만 쓰니까 OV2640용 레지스터 파일만 복사했는데, `Arducam.py`는 시작할 때 `OV2640_reg`와 `OV5642_reg`를 **둘 다** import합니다.
- **해결:** 레지스터 파일 두 개를 모두 Pico에 복사했습니다.

### 3-4. 문제 ②: `OSError: [Errno 19] No such device`

```
File "Arducam.py", line 189, in Camera_Detection
File "Arducam.py", line 233, in wrSensorReg8_8
File "Arducam.py", line 238, in iic_write
OSError: [Errno 19] No such device
```

- **원인:** I²C로 센서에 신호를 보냈는데 센서가 응답(ACK)하지 않았습니다. 코드의 핀 번호는 배선도와 같았으므로 배선이나 접촉 문제로 판단했습니다.
- **확인한 것:** GPIO 번호와 물리 핀 번호 혼동(GP8은 8번 핀이 아니라 11번 핀), SDA/SCL 뒤바뀜, 전원 핀 위치(3V3 OUT은 36번), 브레드보드에서 좌우 핀 합선 여부
- **해결:** 브레드보드 배선을 핀 순서대로 다시 연결한 뒤 `SPI interface OK`를 확인했습니다.

### 3-5. 문제 ③: `KeyboardInterrupt`

- **원인:** 이전 실행이 끝나지 않은 상태에서 다시 실행하자, Thonny가 실행 중인 코드를 강제로 중단했습니다. 이전 실행이 SPI/I²C 핀을 붙잡고 있으면 초기화 단계에서 멈출 수 있습니다.
- **해결:** USB를 다시 연결해 Pico를 초기화한 뒤 한 번만 실행했습니다.

### 3-6. 문제 ④: HostApp에서 Open하면 프로그램이 종료됨

- **원인:** `boot.py`를 넣으면 Pico가 USB 시리얼 포트를 2개 만듭니다. 제가 고른 COM5는 Thonny가 쓰고 있는 **콘솔 포트**였습니다.

```
Pico ─USB─┬─ 콘솔 포트(COM5) ── Thonny (print 출력, 코드 실행)
          └─ 데이터 포트(COM6) ── HostApp (명령 수신, JPEG 전송)
```

- **해결:** HostApp에서 데이터 포트인 COM6을 선택했습니다.

### 3-7. 문제 ⑤: `Camera Open Failure` 반복 (2024년과 같은 지점)

COM6은 `Port Connect Success`까지 되는데, 그다음 단계에서 2024년과 똑같이 `Camera Open Failure`가 반복되었습니다. 포트는 맞으니 이번에는 **예제 코드**를 확인했습니다.

같은 저장소에서 HostApp을 기준으로 작성된 **C 예제**(`C/Examples/Arducam_MINI_2MP_Plus_Videostreaming`)와 **CircuitPython 예제**를 비교해 다음 차이를 찾았습니다.

#### 수정 ①: 명령을 1바이트씩 읽기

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
크기를 지정하지 않고 읽으면, 명령 두 개가 연달아 들어왔을 때 한 번에 읽힐 수 있습니다. 그러면 `int.from_bytes`가 `0x0010` 같은 값을 만들어 어떤 분기에도 걸리지 않습니다.

#### 수정 ②: ACK 응답 추가

C 예제는 명령을 처리할 때마다 `ACK CMD ... END` 형식의 문자열을 PC로 보내지만, CircuitPython 예제에는 이 응답이 없었습니다. 같은 형식의 응답을 추가했습니다.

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

#### 수정 ③: 마지막 데이터 조각 크기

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

원본은 JPEG 데이터 뒤에 버퍼에 남아 있던 이전 데이터를 최대 127바이트까지 붙여서 보냈습니다.

#### 수정 ④: FIFO 길이 검사

C 예제처럼 FIFO 길이가 0이거나 최대치(`0x5FFFF`, 384KB) 이상이면 전송하지 않고 `Size is 0.` 또는 `Over size.` 응답을 보냅니다.

#### 수정 ⑤: 진단 출력

콘솔 포트와 데이터 포트가 분리되어 있다는 점을 이용했습니다. HostApp과의 통신을 방해하지 않고 Thonny에서 받은 명령과 FIFO 길이를 볼 수 있도록 출력 코드를 넣었습니다.

```python
DEBUG = True
...
if DEBUG:
    print("CMD:", hex(value))
...
if DEBUG:
    print("FIFO length:", length)
```

### 3-8. 결과

수정한 코드를 Thonny로 실행해 `SPI interface OK`를 확인한 뒤, HostApp에서 COM6을 열어 영상 수신에 성공했습니다.

<!-- TODO: HostApp 영상 수신 성공 화면을 images/2026_hostapp_success.png로 추가 -->

전체 코드 비교는 [`docs/changes.diff`](docs/changes.diff)에 있습니다.

---

## 4. 한계와 남은 과제

- **어떤 수정이 결정적이었는지는 따로 검증하지 않았습니다.** 수정 ①~④를 적용한 직후에는 실패했고, 진단 출력(⑤)을 넣고 Thonny에서 실행한 상태로 연결했을 때 성공했습니다. 그래서 다음 중 무엇이 영향을 줬는지 아직 구분하지 못했습니다.
  - 코드 수정 자체
  - 카메라 초기화가 끝난 뒤 HostApp을 연결한 순서
  - 출력으로 인해 생긴 짧은 지연

  각 조건을 하나씩 바꿔 가며 확인할 예정입니다.
- **자동 실행 방식은 아직 확인하지 않았습니다.** Thonny 없이 `code.py`로 자동 실행했을 때도 성공하는지 확인해야 합니다.
- **전송 속도:** CircuitPython에서 128바이트씩 읽어 USB로 보내는 구조라 해상도를 높이면 프레임 속도가 크게 떨어집니다. 부드러운 영상이 필요하면 C(Pico SDK) 버전이 적합합니다.
- **2024년의 원래 목표:** Pico W 웹 스트리밍과 식물 측정 시스템 연동은 이번 범위에 포함하지 않았습니다.

## 5. 2024년과 2026년의 차이

| | 2024년 | 2026년 |
|---|---|---|
| 에러 메시지를 대하는 방식 | 메시지 내용(포트 확인)을 그대로 따름 | 포트 연결 성공 여부를 따로 확인해, 메시지가 원인을 정확히 말하지 않는다고 판단 |
| 예제 코드 | 그대로 사용 | 동작이 보장된 C 예제와 비교해 차이를 찾음 |
| 예제의 플랫폼 | 확인하지 않음 (Linux용 예제를 Pico에 사용) | 예제가 어떤 환경용인지 먼저 확인 |
| 디버깅 방법 | 결과(성공/실패)만 확인 | 콘솔 포트로 장치 내부 상태를 출력하며 확인 |
| 막혔을 때 | 다른 방식(Wi-Fi)으로 우회 시도 | 같은 지점을 끝까지 파고듦 |

---

## 6. 저장소 구조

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

## 7. 출처 및 라이선스

- 원본 코드: [ArduCAM/PICO_SPI_CAM](https://github.com/ArduCAM/PICO_SPI_CAM), ISC License, Copyright (c) 2020 The6P4C
- `src/code.py`는 원본 `Python/ArduCAM_Mini_2MP_Plus_VideoStreaming.py`를 수정한 파일입니다. 실행하려면 원본 저장소의 `Arducam.py`, `OV2640_reg.py`, `OV5642_reg.py`, `boot.py`가 필요합니다.
- 모듈 핀 정보: [Arducam Shield Mini 2MP Plus 문서](https://docs.arducam.com/Arduino-SPI-camera/Legacy-SPI-camera/2MP-Plus/)
