"""Generate a pink QR code that opens the online birthday letter.

Install the required package with:
    py -m pip install "qrcode[pil]"

Then run:
    py qr_code_letter.py
"""

from pathlib import Path

import qrcode


LETTER_URL = "https://cerboairah-crypto.github.io/four-python-bday/letter.html"
OUTPUT_FILE = Path(__file__).with_name("letter-qr.png")


def main():
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=12,
        border=4,
    )
    qr.add_data(LETTER_URL)
    qr.make(fit=True)

    image = qr.make_image(fill_color="#b83280", back_color="#ffffff")
    image.save(OUTPUT_FILE)
    print(f"Pink QR code saved to: {OUTPUT_FILE}")
    print(f"Scans to: {LETTER_URL}")


if __name__ == "__main__":
    main()
