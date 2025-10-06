"""
This example presents a sample usecase of the pyajazz module in a Windows environment.
The code allows simulating keyboard media buttons presses for media playback control.
The actions are run using a ThreadPoolExecutor which allows a non-blocking operation 
of the device for more time consuming operations. 

"""

import ctypes
import cv2
import logging
import numpy as np
import sys
import time
import logging

from concurrent.futures import ThreadPoolExecutor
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
    text_font_scale = 1.0
    text_thickness = 2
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


def media_key(media_action: str):
    if media_action == "volume up":
        keycode = 0xAF
    elif media_action == "volume down":
        keycode = 0xAE
    elif media_action == "play/pause":
        keycode = 0xB3
    elif media_action == "next track":
        keycode = 0xB0
    elif media_action == "previous track":
        keycode = 0xB1
    else:
        raise ValueError()

    ctypes.windll.user32.keybd_event(keycode, 0, 0, 0)


if __name__ == "__main__":
    print("Running... Press Ctrl+C to stop. \n")

    device = Device()
    actions_executor = ThreadPoolExecutor() # ThreadPoolExecutor can be used for blocking tasks

    device.on_press( 3, lambda: actions_executor.submit(device.stop))
    device.on_press( 5, lambda: actions_executor.submit(media_key, "next track"))
    device.on_press( 7, lambda: actions_executor.submit(media_key, "volume up"))
    device.on_press( 8, lambda: actions_executor.submit(media_key, "play/pause"))
    device.on_press( 9, lambda: actions_executor.submit(media_key, "volume down"))
    device.on_press(11, lambda: actions_executor.submit(media_key, "previous track"))
    device.on_press(15, lambda: actions_executor.submit(device.sleep))

    print(f"Device status: {device.get_state()}")
    print("Connecting...")
    with device:
        print(f"Device status: {device.get_state()}")

        device.set_button_image( 3, data=generate_button_img("QUIT"))
        device.set_button_image( 5, data=generate_button_img(">>"))
        device.set_button_image( 7, data=generate_button_img("+"))
        device.set_button_image( 8, data=generate_button_img("PLAY"))
        device.set_button_image( 9, data=generate_button_img("-"))
        device.set_button_image(11, data=generate_button_img("<<"))
        device.set_button_image(15, data=generate_button_img("SLP"))

        while device.connected:

            device.handle_pending_inputs()
            time.sleep(0.05)

