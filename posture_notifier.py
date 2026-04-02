import subprocess
import sys


class MacOSNotifier:
    def __init__(self):
        if sys.platform != "darwin":
            raise RuntimeError("MacOSNotifier only works on macOS")

    def send_alert(self, message):
        title = "Pose Corrector"
        subtitle = "Posture Alert"

        applescript = f'''
        tell application "System Events"
            display notification "{message}" with title "{title}" subtitle "{subtitle}" sound name "Glass"
        end tell
        '''

        try:
            subprocess.run(['osascript', '-e', applescript], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Failed to send notification: {e}")
        except FileNotFoundError:
            print("osascript not found. Notifications require macOS with AppleScript support.")
