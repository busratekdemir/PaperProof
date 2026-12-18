"""Metric geometry shared by the camera, PDF and synthetic simulator."""
import cv2
import numpy as np

ARUCO = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
MARKER_MM = 8
WINDOW_MM = 44
# Coordinates in mm relative to centre of A4. +y points down the page.
MARKERS = {0: (-30, -30), 1: (30, -30), 2: (30, 30), 3: (-30, 30)}
PATCHES = ((-9, -9), (9, -9), (-9, 9), (9, 9))
SIZE_MM = 16
PPMM = 12


def marker(i, side):
    return cv2.aruco.generateImageMarker(ARUCO, i, side)


def corners(i):
    return (np.float32([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * (MARKER_MM / 2)
            + np.float32(MARKERS[i]))
