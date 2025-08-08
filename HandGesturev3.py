import cv2
import mediapipe as mp
import numpy as np
import math
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# Initialize pyautogui fail-safe
pyautogui.FAILSAFE = False

# Setup for volume control
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
volMin, volMax = volume.GetVolumeRange()[:2]

# MediaPipe setup
mpHands = mp.solutions.hands
hands = mpHands.Hands(static_image_mode=False, max_num_hands=2, min_detection_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

# Webcam
cap = cv2.VideoCapture(0)
wCam, hCam = 640, 480
cap.set(3, wCam)
cap.set(4, hCam)
screenWidth, screenHeight = pyautogui.size()

def get_landmarks(img, results):
    hand_data = []
    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lmList = []
            for lm in handLms.landmark:
                cx, cy = int(lm.x * wCam), int(lm.y * hCam)
                lmList.append((cx, cy))
            hand_data.append(lmList)
    return hand_data

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)
    hand_data = get_landmarks(img, results)

    mode = ""
    if len(hand_data) == 1:
        mode = "Mouse Mode"
        lmList = hand_data[0]

        # Draw landmarks
        for i, lm in enumerate(lmList):
            cv2.circle(img, lm, 4, (255, 0, 0), -1)

        x1, y1 = lmList[8]   # Index-finger tip
        x2, y2 = lmList[12]   # Middle-finger tip

        # Move cursor
        mouseX = np.interp(x1, [0, wCam], [0, screenWidth])
        mouseY = np.interp(y1, [0, hCam], [0, screenHeight])
        pyautogui.moveTo(mouseX, mouseY)

        # Click on pinch
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 40:
            pyautogui.click()
            cv2.putText(img, 'Click', (x1 + 20, y1), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    elif len(hand_data) == 2:
        mode = "Volume Mode"
        hand1, hand2 = hand_data
        x1, y1 = hand1[8]  # Index tip hand1
        x2, y2 = hand2[8]  # Index tip hand2

        # Draw volume control line
        cv2.line(img, (x1, y1), (x2, y2), (0, 255, 255), 3)
        cv2.circle(img, (x1, y1), 8, (255, 0, 0), cv2.FILLED)
        cv2.circle(img, (x2, y2), 8, (255, 0, 0), cv2.FILLED)

        length = math.hypot(x2 - x1, y2 - y1)

        if 40 < length < 250:
            vol = np.interp(length, [40, 250], [volMin, volMax])
            volume.SetMasterVolumeLevel(vol, None)
            vol_perc = int(np.interp(length, [40, 250], [0, 100]))

            # Display bar
            cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
            volBar = np.interp(length, [40, 250], [400, 150])
            cv2.rectangle(img, (50, int(volBar)), (85, 400), (255, 0, 0), cv2.FILLED)
            cv2.putText(img, f'{vol_perc} %', (40, 430),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
        else:
            cv2.putText(img, 'Move hands closer/farther', (120, 450),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

    # Mode display
    cv2.putText(img, f'Mode: {mode}', (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)

    cv2.imshow("Air Controller", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
