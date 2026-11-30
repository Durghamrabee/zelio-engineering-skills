from datetime import datetime, timedelta
import unittest

from zelio.native.simulator_clock import classify_elapsed, decode_clock, elapsed_bounds


class SimulatorClockTests(unittest.TestCase):
    def test_decodes_known_display_and_rejects_unknown_pixels(self):
        zero = "01110/10001/10011/10101/11001/10001/01110"
        one = "00100/01100/00100/00100/00100/00100/01110"
        two = "01110/10001/00001/00010/00100/01000/11111"
        positions = (26, 42, 74, 90, 122, 138, 154, 170, 202, 218, 250, 266, 298, 314)
        pixels = {}
        for left, digit in zip(positions, "01112020120102", strict=True):
            for y, row in enumerate((zero, one, two)[int(digit)].split("/")):
                for x, dot in enumerate(row):
                    pixels[left + 3 * x, 152 + 3 * y] = (0, 255 if dot == "1" else 132, 0)
        size = (631, 194)
        self.assertEqual(decode_clock(size, pixels.__getitem__), datetime(2020, 11, 1, 12, 1, 2))
        self.assertIsNone(decode_clock((632, 194), pixels.__getitem__))
        pixels[26, 152] = (255, 255, 255)
        self.assertIsNone(decode_clock(size, pixels.__getitem__))
        pixels[26, 152] = (0, 255, 0)
        self.assertIsNone(decode_clock(size, pixels.__getitem__))

    def test_elapsed_bounds_include_quantization_and_midnight(self):
        start = datetime(2026, 11, 30, 23, 59, 59)
        observation = (start + timedelta(seconds=8), start + timedelta(seconds=9))
        self.assertEqual(elapsed_bounds((start, start), observation), (6, 11))
        self.assertIsNone(elapsed_bounds(observation, (start, start)))
        self.assertIsNone(elapsed_bounds((None, start), observation))

    def test_boundary_samples_remain_inconclusive(self):
        self.assertEqual(classify_elapsed((3, 11), 2, 12), "consistent")
        self.assertEqual(classify_elapsed((3, 12), 2, 12), "inconclusive")
        self.assertEqual(classify_elapsed((12, 15), 2, 12), "outside")
        self.assertEqual(classify_elapsed(None, 2, 12), "inconclusive")
