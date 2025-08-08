import cv2
import psutil
from ultralytics import YOLO

# Load YOLOv8 model (you can change to yolov8s.pt, yolov8m.pt, etc.)
model = YOLO("yolov8n.pt")  # 'n' = nano = fast and light

# Start webcam
cap = cv2.VideoCapture(0)  # 0 is the default camera

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Resize for faster performance (optional)
    frame = cv2.resize(frame, (640, 480))

    # Run object detection
    results = model.predict(source=frame, conf=0.4, verbose=False)

    # Draw detected objects
    for r in results:
        for box in r.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            conf = box.conf[0]

            # Draw box and label
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
            cv2.putText(frame, f'{label} {conf:.2f}', (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

    # Get system stats
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent

    # Draw HUD box
    cv2.rectangle(frame, (10, 10), (160, 70), (0, 0, 0), -1)  # solid background
    cv2.putText(frame, f'CPU: {cpu}%', (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    cv2.putText(frame, f'RAM: {ram}%', (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Display the frame
    cv2.imshow("HUD - Smart View", frame)

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()


#
# I want to build a real-time, Iron Man-style Heads-Up Display (HUD) using my Windows PC and webcam. It should show a live camera feed, detect objects using YOLOv8, and overlay minimal system stats like CPU and RAM usage in a clean, futuristic-looking GUI. I want the HUD to be non-intrusive and responsive, with a focus on clarity and design.
#
# Please give me:
# - A complete working Python script using OpenCV, Ultralytics YOLOv8, and psutil
# - Suggestions for sleek, semi-transparent overlay styling
# - Optional enhancements like FPS counter, object-specific filtering (e.g., detect only "person"), and voice alerts
# - Tips for scaling this into a modular project (future: AR glasses, smart surveillance, drone vision, etc.)
#
# I want clean code, minimal dependencies, and an easy way to build on top of this later.
#
# Optional: Prepare a modular folder structure if I'm ready to turn it into a full app.
