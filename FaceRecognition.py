import face_recognition
import cv2

# Capture image
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
cv2.imwrite("authorized_face.jpg", frame)
cap.release()
