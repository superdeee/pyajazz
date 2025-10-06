"""
This example show basic functionalities of the device including setting and clearing 
button images, handling press events and sample implementation of toggle functionality.
"""

import logging
import sys
import time
import logging
import numpy as np
import cv2

from functools import partial
from pyajazz import Device


logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

def generate_button_img(text: str):
    button_size = 96
    text_color = (255, 255, 255)
    text_font = cv2.FONT_HERSHEY_SIMPLEX
    text_font_scale = 2.0
    text_thickness = 3
    bg_color = (240, 150, 60)
    border_color = (220, 50, 20)
    border_size = 5
    img_size = (button_size-2*border_size, button_size-2*border_size, 3)
    
    image = np.full(img_size, bg_color, dtype=np.uint8)
    (text_width, text_height), _ = cv2.getTextSize(text, text_font, text_font_scale, text_thickness)
    x = (image.shape[1] - text_width) // 2
    y = (image.shape[0] + text_height) // 2
    cv2.putText(image, text, (x, y), text_font, text_font_scale, text_color, text_thickness, lineType=cv2.LINE_AA)
    image = cv2.copyMakeBorder(
        image,
        border_size, border_size, border_size, border_size,
        borderType=cv2.BORDER_CONSTANT,
        value=border_color
    )

    image = cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)
    success, encoded_image = cv2.imencode('.jpg', image, [int(cv2.IMWRITE_JPEG_QUALITY), 40])

    if success:
        output = encoded_image.tobytes()
        return output
    else:
        raise ValueError()


class ToggleHandler:
    state: list[bool]
    device: Device

    def __init__(self, device: Device):
        self.state = [False] * 15
        self.device = device

        for button_id in range(1, 15+1):
            device.on_press(button_id, partial(self.toggle, button_id))

    def toggle(self, btn: int):
        if not self.state[btn-1]:
            self.device.set_button_image(btn, data=generate_button_img(str(btn)))
            self.state[btn-1] = True
        else:
            self.device.clear_button_image(btn)
            self.state[btn-1] = False


if __name__ == "__main__":
    print("Running... Press Ctrl+C to stop. \n")

    device = Device()
    toggle = ToggleHandler(device)

    print(f"Device status: {device.get_state()}")
    print("Connecting...")
    with device:
        print(f"Device status: {device.get_state()}")

        while device.connected:

            device.handle_pending_inputs()
            time.sleep(0.05)


