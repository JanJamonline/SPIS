"""
SPIS Scheduled Runner

Runs SOL bias analysis every 60 seconds.
"""

import time
from spis_analyzer import analyze_sol
from reporting.report_formatter import ReportFormatter


def run_scheduler(interval_seconds: int = 60):

    print("SPIS Scheduled Runner Started")
    print(f"Polling interval: {interval_seconds} seconds")
    print("Press Ctrl+C to stop\n")

    while True:
        try:
            raw = analyze_sol()
            report = ReportFormatter.format_report(raw)

            print("========================================")
            for key, value in report.items():
                print(f"{key}: {value}")
            print("========================================\n")

            time.sleep(interval_seconds)

        except KeyboardInterrupt:
            print("\nSPIS Scheduler Stopped")
            break

        except Exception as e:
            print(f"Error occurred: {e}")
            time.sleep(interval_seconds)


if __name__ == "__main__":
    run_scheduler(60)
