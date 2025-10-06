"""
This example shows how the device handles images of shape different than 16*M x 16*N.
It can be observed that the actual displayed picture is always 80x80, while the left 
and bottom edges are extrapolated by the device.
"""

import cv2
import logging
import numpy as np
import sys
import time
import logging

from pyajazz import Device


logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

def gradient_square(size: int, base_size: int) -> np.ndarray:

    hue_x = np.linspace(0, 179, base_size, dtype=np.uint8)
    hue_y = np.linspace(0, 179, base_size, dtype=np.uint8)
    hue_grid_x, hue_grid_y = np.meshgrid(hue_x, hue_y)

    hue = ((hue_grid_x + hue_grid_y) / 2).astype(np.uint8)
    sat = np.full_like(hue, 255, dtype=np.uint8)
    val = np.full_like(hue, 255, dtype=np.uint8)
    hsv = cv2.merge([hue, sat, val])
    bgr = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    bgr = bgr[:size, :size, :]
    success, encoded_image = cv2.imencode('.jpg', bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 100])

    if success:
        return encoded_image.tobytes()
    else:
        raise ValueError()


if __name__ == "__main__":
    print("Running... Press Ctrl+C to stop. \n")

    device = Device()

    print(f"Device status: {device.get_state()}")
    print("Connecting...")
    with device:
        print(f"Device status: {device.get_state()}")

        device.set_button_image( 1, data=gradient_square(65, 80))
        device.set_button_image( 2, data=gradient_square(66, 80))
        device.set_button_image( 3, data=gradient_square(67, 80))
        device.set_button_image( 4, data=gradient_square(68, 80))
        device.set_button_image( 5, data=gradient_square(69, 80))
        device.set_button_image( 6, data=gradient_square(70, 80))
        device.set_button_image( 7, data=gradient_square(71, 80))
        device.set_button_image( 8, data=gradient_square(72, 80))
        device.set_button_image( 9, data=gradient_square(73, 80))
        device.set_button_image(10, data=gradient_square(74, 80))
        device.set_button_image(11, data=gradient_square(75, 80))
        device.set_button_image(12, data=gradient_square(76, 80))
        device.set_button_image(13, data=gradient_square(77, 80))
        device.set_button_image(14, data=gradient_square(78, 80))
        device.set_button_image(15, data=gradient_square(79, 80))

        while device.connected:

            device.handle_pending_inputs()
            time.sleep(0.05)

