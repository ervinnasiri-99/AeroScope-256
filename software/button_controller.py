"""
AeroScope-256 — HAT Physical Buttons & Status LEDs Controller
BCM Pins:
  Buttons (active-low with internal pull-up):
    GPIO 22 -> Next Mode
    GPIO 23 -> Play / Pause
    GPIO 24 -> Calibration Pattern
  LEDs (with 330 ohm series resistor):
    GPIO 25 -> Active / Drawing
    GPIO 26 -> Web / Ready
Safely no-ops when running on Windows/PC simulator.
"""

from __future__ import annotations

import os
from typing import Callable, Optional


class ButtonController:
    def __init__(
        self,
        on_next_mode: Callable[[], None],
        on_toggle_play: Callable[[], None],
        on_calibration: Callable[[], None],
    ):
        self.enabled = False
        self._gpio = None
        self._on_next_mode = on_next_mode
        self._on_toggle_play = on_toggle_play
        self._on_calibration = on_calibration

        if os.name != "posix" or not os.path.exists("/dev/gpiomem"):
            return

        try:
            import RPi.GPIO as GPIO  # type: ignore

            GPIO.setwarnings(False)
            GPIO.setmode(GPIO.BCM)

            for pin, cb in [
                (22, self._on_next_mode),
                (23, self._on_toggle_play),
                (24, self._on_calibration),
            ]:
                GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
                GPIO.add_event_detect(
                    pin, GPIO.FALLING, callback=lambda _ch, fn=cb: fn(), bouncetime=250
                )

            GPIO.setup(25, GPIO.OUT, initial=GPIO.HIGH)
            GPIO.setup(26, GPIO.OUT, initial=GPIO.HIGH)

            self._gpio = GPIO
            self.enabled = True
        except Exception:
            self.enabled = False
            self._gpio = None

    def set_leds(self, active: Optional[bool] = None, ready: Optional[bool] = None) -> None:
        if not self.enabled or self._gpio is None:
            return
        if active is not None:
            self._gpio.output(25, self._gpio.HIGH if active else self._gpio.LOW)
        if ready is not None:
            self._gpio.output(26, self._gpio.HIGH if ready else self._gpio.LOW)

    def close(self) -> None:
        if self.enabled and self._gpio is not None:
            try:
                self._gpio.output(25, self._gpio.LOW)
                self._gpio.output(26, self._gpio.LOW)
                self._gpio.cleanup([22, 23, 24, 25, 26])
            except Exception:
                pass
            self.enabled = False
