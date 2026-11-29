import time as utime
import busio
import board
import usb_cdc
from Arducam import *
from board import *

# ------------------------------------------------------------
# Arducam Mini 2MP Plus (OV2640) + Raspberry Pi Pico (CircuitPython)
# HostApp 호환 수정판 (2026-11-29)
#
# 원본: ArduCAM/PICO_SPI_CAM - Python/ArduCAM_Mini_2MP_Plus_VideoStreaming.py
#       https://github.com/ArduCAM/PICO_SPI_CAM (ISC License)
#
# 변경 사항
#  1. 명령을 1바이트씩 읽도록 수정 (여러 명령이 한 번에 읽혀 합쳐지는 문제 방지)
#  2. 명령마다 C 예제와 같은 형식의 ACK 문자열 응답 추가
#  3. 마지막 데이터 조각 전송 시 남은 바이트만 보내도록 수정
#  4. FIFO 길이가 0이거나 최대치 이상이면 전송하지 않음
#  5. 반복되는 elif 분기를 표(list)로 정리 (동작은 동일)
#  6. 진단용 출력(DEBUG) 추가
# ------------------------------------------------------------

DEBUG = True                 # True면 받은 명령과 FIFO 길이를 콘솔(Thonny)에 출력

once_number = 128
MAX_FIFO_SIZE = 0x5FFFF      # 2MP Plus FIFO 최대 크기 (384KB)

mode = 0
start_capture = 0
stop_flag = 0
value = 0
buffer = bytearray(once_number)

SIZE_NAMES = ["160x120", "176x144", "320x240", "352x288", "640x480",
              "800x600", "1024x768", "1280x1024", "1600x1200"]
SIZE_CODES = [OV2640_160x120, OV2640_176x144, OV2640_320x240,
              OV2640_352x288, OV2640_640x480, OV2640_800x600,
              OV2640_1024x768, OV2640_1280x1024, OV2640_1600x1200]

LIGHT_MODES = [(Auto, "Auto"), (Sunny, "Sunny"), (Cloudy, "Cloudy"),
               (Office, "Office"), (Home, "Home")]
SATURATIONS = [(Saturation2, "Saturation+2"), (Saturation1, "Saturation+1"),
               (Saturation0, "Saturation+0"), (Saturation_1, "Saturation-1"),
               (Saturation_2, "Saturation-2")]
BRIGHTNESSES = [(Brightness2, "Brightness+2"), (Brightness1, "Brightness+1"),
                (Brightness0, "Brightness+0"), (Brightness_1, "Brightness-1"),
                (Brightness_2, "Brightness-2")]
CONTRASTS = [(Contrast2, "Contrast+2"), (Contrast1, "Contrast+1"),
             (Contrast0, "Contrast+0"), (Contrast_1, "Contrast-1"),
             (Contrast_2, "Contrast-2")]
EFFECTS = [(Antique, "Antique"), (Bluish, "Bluish"), (Greenish, "Greenish"),
           (Reddish, "Reddish"), (BW, "BW"), (Negative, "Negative"),
           (BWnegative, "BWnegative"), (Normal, "Normal")]


def send_ack(msg):
    usb_cdc.data.write(("ACK CMD " + msg + " END").encode())


# ---------------- 카메라 초기화 ----------------
mycam = ArducamClass(OV2640)
mycam.Camera_Detection()
mycam.Spi_Test()
mycam.Camera_Init()
utime.sleep(1)
mycam.clear_fifo_flag()

usb_cdc.data.timeout = 0     # read가 대기하지 않도록 설정


def read_fifo_burst():
    length = mycam.read_fifo_length()
    if DEBUG:
        print("FIFO length:", length)
    if length >= MAX_FIFO_SIZE:
        send_ack("Over size.")
        mycam.clear_fifo_flag()
        return False
    if length == 0:
        send_ack("Size is 0.")
        mycam.clear_fifo_flag()
        return False

    remaining = length
    view = memoryview(buffer)
    mycam.SPI_CS_LOW()
    mycam.set_fifo_burst()
    while remaining > 0:
        n = once_number if remaining >= once_number else remaining
        mycam.spi.readinto(buffer, start=0, end=n)
        usb_cdc.data.write(view[:n])
        remaining -= n
    mycam.SPI_CS_HIGH()
    mycam.clear_fifo_flag()
    return True


def handle_settings(cmd):
    # 밝기/채도 등 설정 명령 처리. 처리했으면 True
    if 0x40 <= cmd <= 0x44:
        code, name = LIGHT_MODES[cmd - 0x40]
        mycam.OV2640_set_Light_Mode(code)
    elif 0x50 <= cmd <= 0x54:
        code, name = SATURATIONS[cmd - 0x50]
        mycam.OV2640_set_Color_Saturation(code)
    elif 0x60 <= cmd <= 0x64:
        code, name = BRIGHTNESSES[cmd - 0x60]
        mycam.OV2640_set_Brightness(code)
    elif 0x70 <= cmd <= 0x74:
        code, name = CONTRASTS[cmd - 0x70]
        mycam.OV2640_set_Contrast(code)
    elif 0x80 <= cmd <= 0x87:
        code, name = EFFECTS[cmd - 0x80]
        mycam.OV2640_set_Special_effects(code)
    else:
        return False
    send_ack("Set to " + name)
    return True


# ---------------- 메인 루프 ----------------
while True:
    if usb_cdc.data.in_waiting > 0:
        value = usb_cdc.data.read(1)[0]      # 명령은 항상 1바이트씩 처리
        if DEBUG:
            print("CMD:", hex(value))

        if value <= 8:
            mycam.OV2640_set_JPEG_size(SIZE_CODES[value])
            send_ack("switch to OV2640_" + SIZE_NAMES[value])
        elif value == 0x10:
            mode = 1
            start_capture = 1
            send_ack("CAM start single shoot.")
        elif value == 0x11:
            mycam.set_format(JPEG)
            mycam.Camera_Init()
            mycam.set_bit(ARDUCHIP_TIM, VSYNC_LEVEL_MASK)
        elif value == 0x20:
            mode = 2
            start_capture = 2
            stop_flag = 0
            send_ack("CAM start video streaming.")
        elif value == 0x21:
            stop_flag = 1
            send_ack("CAM stop video streaming.")
        else:
            handle_settings(value)

    if mode == 1:
        if start_capture == 1:
            mycam.flush_fifo()
            mycam.clear_fifo_flag()
            mycam.start_capture()
            start_capture = 0
        if mycam.get_bit(ARDUCHIP_TRIG, CAP_DONE_MASK) != 0:
            send_ack("CAM Capture Done.")
            read_fifo_burst()
            mode = 0
    elif mode == 2:
        if stop_flag == 0:
            if start_capture == 2:
                start_capture = 0
                mycam.flush_fifo()
                mycam.clear_fifo_flag()
                mycam.start_capture()
            if mycam.get_bit(ARDUCHIP_TRIG, CAP_DONE_MASK) != 0:
                read_fifo_burst()
                start_capture = 2
        else:
            mode = 0
            start_capture = 0
