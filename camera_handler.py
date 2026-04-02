import cv2
import time
import os
import tempfile
from datetime import datetime


class CameraCapture:
    def __init__(self, interval=5, debug=False):
        self.interval = interval
        self.cap = None
        self.temp_dir = tempfile.gettempdir()
        self.debug = debug

    def initialize(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Could not open camera. Make sure camera permissions are granted.")
        print(f"Camera initialized successfully")

    def capture_image(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_path = os.path.join(self.temp_dir, f"pose_capture_{timestamp}.jpg")

        ret, frame = self.cap.read()
        if not ret:
            raise RuntimeError("Failed to capture frame from camera")

        cv2.imwrite(temp_path, frame)
        
        if self.debug:
            print(f"Showing captured image for debugging...")
            cv2.imshow("Captured Image", frame)
            cv2.waitKey(1000)
            cv2.destroyAllWindows()
        
        return temp_path

    def run_interval_loop(self, callback):
        try:
            while True:
                time.sleep(self.interval)
                
                image_path = self.capture_image()
                print(f"Image captured: {image_path}")

                callback(image_path)

        except KeyboardInterrupt:
            print("\nStopping pose corrector...")

    def release(self):
        if self.cap:
            self.cap.release()
            print("Camera released")
