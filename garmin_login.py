#!/usr/bin/env python3
"""One-off Garmin Connect login. Saves tokens to ~/.garminconnect so sync_garmin.py can run
without your password. Run again whenever sync says "Garmin login failed".

Your email and password go only to Garmin (the library refuses any other host) and are never
written to disk or printed. Only the login tokens are saved, readable by you alone.
"""
import getpass
import os
import sys

TOKEN_DIR = os.path.expanduser("~/.garminconnect")


def main():
    try:
        from garminconnect import Garmin
    except ImportError:
        print("Install the Garmin library first:  pip install -r requirements.txt")
        sys.exit(1)
    email = input("Garmin email: ").strip()
    password = getpass.getpass("Garmin password: ")
    os.makedirs(TOKEN_DIR, mode=0o700, exist_ok=True)
    client = Garmin(email, password, prompt_mfa=lambda: input("Garmin code (check your email/app): ").strip())
    try:
        client.login(TOKEN_DIR)
    except Exception as e:
        print(f"Login failed: {e}")
        sys.exit(1)
    print("Logged in. Now run:  python3 sync_garmin.py --push")


if __name__ == "__main__":
    main()
