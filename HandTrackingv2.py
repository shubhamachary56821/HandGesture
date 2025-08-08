import cv2
import mediapipe as mp
import pyautogui

mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

screen_width, screen_height = pyautogui.size()

cap = cv2.VideoCapture(0)
frame_width, frame_height = 640, 480

cap.set(3, frame_width)
cap.set(4, frame_height)

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)  # Mirror image
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

            lm = handLms.landmark[8]  # Index fingertip

            x_pix = int(lm.x * frame_width)
            y_pix = int(lm.y * frame_height)

            screen_x = int(screen_width * lm.x)
            screen_y = int(screen_height * lm.y)

            cv2.circle(img, (x_pix, y_pix), 10, (255, 0, 255), cv2.FILLED)
            cv2.putText(img, f'Index Tip: {x_pix}, {y_pix}', (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)

            pyautogui.moveTo(screen_x, screen_y)  # Move the mouse!

    cv2.imshow("Finger Tracking - Mouse Control", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
