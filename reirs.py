#!/usr/bin/env python3

import subprocess
import sys

def main():
    service_name = "remodash"
    print(f"Restarting {service_name} service...")
    try:
        subprocess.run(["sudo", "systemctl", "restart", service_name], check=True)
        print(f"Successfully restarted {service_name}.")
        subprocess.run(["sudo", "systemctl", "status", service_name, "--no-pager"])
    except subprocess.CalledProcessError as e:
        print(f"Failed to restart {service_name}: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
