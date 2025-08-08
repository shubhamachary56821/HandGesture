import cv2
import mediapipe as mp
mpFaceMesh = mp.solutions.face_mesh
face_mesh = mpFaceMesh.FaceMesh(static_image_mode=False, max_num_faces=1, min_detection_confidence=0.7)

import numpy as np
import math
import pyautogui
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import time



prev_time = 0

# For smoothing mouse movement
prev_positions = []
max_buffer_len = 5

def smooth_position(x, y):
    prev_positions.append((x, y))
    if len(prev_positions) > max_buffer_len:
        prev_positions.pop(0)
    avg_x = int(sum(pos[0] for pos in prev_positions) / len(prev_positions))
    avg_y = int(sum(pos[1] for pos in prev_positions) / len(prev_positions))
    return avg_x, avg_y


def compute_EAR(eye):
    # Eye Aspect Ratio calculation
    A = math.hypot(eye[1][0] - eye[5][0], eye[1][1] - eye[5][1])
    B = math.hypot(eye[2][0] - eye[4][0], eye[2][1] - eye[4][1])
    C = math.hypot(eye[0][0] - eye[3][0], eye[0][1] - eye[3][1])
    ear = (A + B) / (2.0 * C)
    return ear



# Initialize pyautogui fail-safe
pyautogui.FAILSAFE = False

click_cooldown = 1  #seconds
last_click_time = 0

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

    face_results = face_mesh.process(imgRGB)

    if face_results.multi_face_landmarks:
        face_landmarks = face_results.multi_face_landmarks[0]
        ih, iw, _ = img.shape

        # Eye landmark indices from Face Mesh
        LEFT_EYE = [33, 160, 158, 133, 153, 144]
        RIGHT_EYE = [362, 385, 387, 263, 373, 380]

        left_eye = [(int(face_landmarks.landmark[i].x * iw), int(face_landmarks.landmark[i].y * ih)) for i in LEFT_EYE]
        right_eye = [(int(face_landmarks.landmark[i].x * iw), int(face_landmarks.landmark[i].y * ih)) for i in
                     RIGHT_EYE]

        left_ear = compute_EAR(left_eye)
        right_ear = compute_EAR(right_eye)
        EAR_THRESHOLD = 0.22

        if left_ear < EAR_THRESHOLD and right_ear < EAR_THRESHOLD:
            cv2.putText(img, 'Blink Detected - Exiting', (150, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
            cv2.imshow("Air Controller", img)
            cv2.waitKey(1500)
            break

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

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
        # Calculate midpoint between index and middle finger-tips
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        mouseX = np.interp(cx, [0, wCam], [0, screenWidth])
        mouseY = np.interp(cy, [0, hCam], [0, screenHeight])
        smoothX, smoothY = smooth_position(mouseX, mouseY)
        pyautogui.moveTo(smoothX, smoothY)

        # Show the midpoint for visual feedback
        cv2.circle(img, (cx, cy), 8, (0, 255, 0), cv2.FILLED)

        # Click when index and middle finger are close
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 40:
            if time.time() - last_click_time > click_cooldown:
                pyautogui.click()
                last_click_time = time.time()
                cv2.putText(img, 'Click', (cx + 20, cy), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            # pyautogui.click()
            cv2.putText(img, 'Click', (cx + 20, cy), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            # --- Click & Hold Detection ---
            ix_tip, iy_tip = lmList[8]  # Index tip
            mx_tip, my_tip = lmList[12]  # Middle tip
            rx_tip, ry_tip = lmList[16]  # Ring tip

            ix_base, iy_base = lmList[5]  # Index base
            mx_base, my_base = lmList[9]  # Middle base
            rx_base, ry_base = lmList[13]  # Ring base

            # Calculate distances to base joints
            d1 = math.hypot(ix_tip - ix_base, iy_tip - iy_base)
            d2 = math.hypot(mx_tip - mx_base, my_tip - my_base)
            d3 = math.hypot(rx_tip - rx_base, ry_tip - ry_base)

            # If all three fingers are close to base — treat as fist (click & hold)
            if all(d < 30 for d in[d1, d2, d3] )and dist > 40:
                pyautogui.mouseDown()
                cv2.putText(img, 'Hold', (ix_tip + 20, iy_tip), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            else:
                pyautogui.mouseUp()

    # # Detect scroll gesture - fingers pointing up
    # if abs(x1 - x2) < 20 and abs(y1 - y2) > 60:
    #     scroll_amount = int((y2 - y1) / 10)
    #     pyautogui.scroll(-scroll_amount)
    #     cv2.putText(img, 'Scrolling', (cx + 30, cy - 30),
    #                 cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
     #
    #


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


        # # Check for "clap to exit"
        # tips = [4, 8, 12, 16, 20]  # Thumb to pinky tips
        # is_clap = True
        # for tip_id in tips:
        #     x1, y1 = hand1[tip_id]
        #     x2, y2 = hand2[tip_id]
        #     dist = math.hypot(x2 - x1, y2 - y1)
        #     if dist > 40:  # Threshold to detect "clap"
        #         is_clap = False
        #         break
        #
        # if is_clap:
        #     cv2.putText(img, 'Clap Detected - Exiting', (150, 50),
        #                 cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)
        #     cv2.imshow("Air Controller", img)
        #     cv2.waitKey(1500)  # Delay to display the message
        #     break

    # Mode display
    cv2.putText(img, f'Mode: {mode}', (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2)

    cv2.imshow("Air Controller", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
