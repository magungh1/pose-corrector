import argparse
import os
import signal
import sys
import time
from camera_handler import CameraCapture
from openrouter_client import OpenRouterClient
from posture_notifier import MacOSNotifier


def signal_handler(sig, frame):
    print("\nGracefully shutting down...")
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, signal_handler)

    parser = argparse.ArgumentParser(description="Pose Corrector - Monitor your posture using AI")
    parser.add_argument("--model", type=str, default="nvidia/nemotron-nano-12b-v2-vl:free",
                        help="OpenRouter model to use")
    parser.add_argument("--duration", type=int, default=None,
                        help="Session duration in minutes (optional)")
    parser.add_argument("--interval", type=int, default=5,
                        help="Capture interval in seconds (default: 5)")
    parser.add_argument("--debug", action="store_true",
                        help="Show captured images for debugging")

    args = parser.parse_args()

    print("Pose Corrector Starting...")
    
    if args.model != "nvidia/nemotron-nano-12b-v2-vl:free":
        print(f"Model: {args.model}")
    
    if args.interval != 5:
        print(f"Interval: {args.interval} seconds")
    
    if args.duration:
        print(f"Duration: {args.duration} minutes")
    
    print("Press Ctrl+C to stop\n")

    good_posture_count = 0
    bad_posture_count = 0
    no_people_count = 0

    try:
        camera = CameraCapture(interval=args.interval, debug=args.debug)
        client = OpenRouterClient(model=args.model)
        notifier = MacOSNotifier()

        camera.initialize()

        session_start_time = None
        if args.duration:
            session_start_time = time.time()

        def process_image(image_path):
            nonlocal good_posture_count, bad_posture_count, no_people_count

            try:
                result = client.analyze_posture(image_path)

                if result["status"] == "bad":
                    bad_posture_count += 1
                    issue = result["issue"] or "Posture needs correction"
                    print(f"❌ Bad posture: {issue}")
                    notifier.send_alert(issue)
                elif result["status"] == "good":
                    good_posture_count += 1
                    print("✓ Good posture")
                elif result["status"] == "no_people":
                    no_people_count += 1
                    print("⚠️  No people detected")
                else:
                    print(f"⚠️  Unknown result: {result['issue']}")

                print(f"Good: {good_posture_count} | Bad: {bad_posture_count} | No People: {no_people_count}\n")

                if session_start_time:
                    elapsed = time.time() - session_start_time
                    if elapsed >= args.duration * 60:
                        print("Session duration reached. Stopping...")
                        camera.release()
                        sys.exit(0)

            except Exception as e:
                print(f"Error processing image: {e}\n")

        camera.run_interval_loop(process_image)

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        print(f"\nSession Summary - Good: {good_posture_count} | Bad: {bad_posture_count} | No People: {no_people_count}")


if __name__ == "__main__":
    main()