# camera_snapshot.py
import cv2

def main():
    cap = cv2.VideoCapture(0)   # 0 = default webcam
    if not cap.isOpened():
        print("Cannot open camera. Close other apps using webcam and try again.")
        return
    ret, frame = cap.read()
    cap.release()
    if not ret:
        print("Failed to grab frame.")
        return
    # Save snapshot
    fname = "snapshot.jpg"
    cv2.imwrite(fname, frame)
    print(f"Saved snapshot to {fname}")

if __name__ == "__main__":
    main()
