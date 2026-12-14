#!/usr/bin/env python3
"""
Simple serial data reader: reads from /dev/ttyACM0 and saves to a file.
Usage: python3 serial_reader.py [output_file]
"""

import sys
import serial
import serial.tools.list_ports
import json
import time


def find_serial_port():
    """Find the first available ACM/USB serial port."""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if "Pico" in port.description:
            print(f"[+] Found serial port: {port.device}")
            return port.device
    print("[-] No ACM/USB serial ports found.")
    return None


def read_serial(port, filename, baudrate=115200, timeout=0.1, duration=None):
    """Read serial data and save to file as JSONL."""
    if not port:
        print("[-] No serial port specified or found.")
        return

    print(f"[+] Opening {port} at {baudrate} baud...")
    set = serial.Serial(port, baudrate, timeout=timeout)

    # Give hardware time to initialize
    time.sleep(0.5)

    output_file = sys.argv[1] if len(sys.argv) > 1 else "data/" + filename + ".jsonl"
    print(f"[+] Writing to {output_file}")

    start_time = time.time()

    try:
        with open(output_file, "w", encoding="utf-8") as f:
            while True:
                elapsed = time.time() - start_time
                if duration is not None and elapsed >= duration:
                    print(f"[+] Duration ({duration}s) reached. Stopping.")
                    break

                if set.in_waiting > 0:
                    waiting = set.in_waiting
                    data = set.read(set.in_waiting)
                    for line in data.decode("utf-8").splitlines():
                        line = line.strip()
                        if line:
                            line = line.replace("'", '"')
                            try:
                                obj = json.loads(line)
                                f.write(line + "\n")
                            except json.JSONDecodeError:
                                pass
                elif set.in_waiting == 0:
                    time.sleep(0.005)

                time.sleep(0.2)
        print("[+] Done!")
    except KeyboardInterrupt:
        print("\n[+] Interrupted by user.")
    finally:
        set.close()
        print(f"[+] Serial port closed.")


if __name__ == "__main__":
    filename = input("Enter name for recording: ")
    duration = int(input("Enter duration for recording: "))
    port = find_serial_port()
    if port:
        read_serial(port, filename, timeout=10, duration=duration)
