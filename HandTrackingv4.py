import cv2
import mediapipe as mp
import pyautogui
import math

mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

screen_width, screen_height = pyautogui.size()
cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

click_threshold = 25  # Pixels

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lmList = []
            for id, lm in enumerate(handLms.landmark):
                h, w, _ = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((cx, cy))

            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

            index_x, index_y = lmList[8]
            thumb_x, thumb_y = lmList[4]

            # Draw circles for visual feedback
            cv2.circle(img, (index_x, index_y), 8, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (thumb_x, thumb_y), 8, (0, 255, 255), cv2.FILLED)

            # Move mouse
            screen_x = int(lmList[8][0] * screen_width / 640)
            screen_y = int(lmList[8][1] * screen_height / 480)
            pyautogui.moveTo(screen_x, screen_y)

            # Calculate distance between index finger and thumb
            distance = math.hypot(thumb_x - index_x, thumb_y - index_y)

            if distance < click_threshold:
                pyautogui.click()
                cv2.putText(img, 'Click!', (50, 100),
                            cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)

    cv2.imshow("Mouse Click Gesture", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


# Add this helper function to detect finger status
def fingers_up(lmList):
    fingers = []

    # Thumb: right hand logic
    fingers.append(1 if lmList[4][0] > lmList[3][0] else 0)

    # 4 fingers
    for tipId in [8, 12, 16, 20]:
        fingers.append(1 if lmList[tipId][1] < lmList[tipId - 2][1] else 0)

    return fingers



cap.release()
cv2.destroyAllWindows()


