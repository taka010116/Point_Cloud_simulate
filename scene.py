import cv2
import os

video_path = "movie/can.mp4"
output_dir = "frames"
os.makedirs(output_dir, exist_ok=True)

cap = cv2.VideoCapture(video_path)
frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
step = max(frame_count // 100, 1)  # 50枚に分割

idx = 0
saved = 0
while True:
    ret, frame = cap.read()
    if not ret:
        break
    if idx % step == 0:
        cv2.imwrite(f"{output_dir}/frame_{saved:04d}.png", frame)
        saved += 1
    idx += 1

cap.release()
print(f"Saved {saved} frames")
