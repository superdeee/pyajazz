"""
This example shows how a single image can be displayed on the right side bar of the device.
In the current setup it doesn't matter if an image is sent to area 16, 17, 18. Exploiting 
the overflow feature results in setting the same screen area regardless of the position ID.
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


def gradient_bar(bar_height: int):
    # bar size: 400x82
    top_pad, bottom_pad, left_pad, right_pad = 442-bar_height, 38, 12, 2
    img_height, img_width = 480-top_pad-bottom_pad, 82

    hue_image = np.linspace([0]*img_width, [179]*img_width, img_height, dtype=np.uint8, axis=0)
    saturation = np.full_like(hue_image, 255)
    value = np.full_like(hue_image, 255)
    hsv_image = cv2.merge([hue_image, saturation, value])
    rainbow_bgr = cv2.cvtColor(hsv_image, cv2.COLOR_HSV2BGR)

    padded_image = cv2.copyMakeBorder(
        rainbow_bgr,
        top=top_pad,
        bottom=bottom_pad,
        left=left_pad,
        right=right_pad,
        borderType=cv2.BORDER_CONSTANT,
        value=(0, 0, 0)  # black padding
    )

    padded_image = cv2.rotate(padded_image, cv2.ROTATE_90_COUNTERCLOCKWISE)
    success, encoded_image = cv2.imencode('.jpg', padded_image, [int(cv2.IMWRITE_JPEG_QUALITY), 70])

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
        
        bar_height, bar_grow = 0, True
        while device.connected:

            if bar_height:
                device.set_button_image(16, data=gradient_bar(bar_height))
                device.set_brightness(bar_height//4)

            if bar_grow:
                bar_height+=1
                if bar_height >= 400:
                    bar_grow = False
            else:
                bar_height-=1
                if bar_height <= 0:
                    bar_grow = True
                
            time.sleep(0.01)
