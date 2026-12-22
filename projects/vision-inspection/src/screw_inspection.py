import cv2
import numpy as np

ARUCO_DICT = cv2.aruco.DICT_6X6_50
CAM_INDEX = 0
FRAME_W = 800
FRAME_H = 500
WINDOW_W = 800
WINDOW_H = 600

CIRCLE_R_MIN_REL = 0.18
CIRCLE_R_MAX_REL = 0.65
CIRCLE_MIN_DIST_REL = 0.60
HOUGH_PARAM1 = 100
HOUGH_PARAM2 = 38
MARKER_EXCLUDE_REL = 0.70

CENTER_REL = 0.60
RING_INNER_REL = 1.10
RING_OUTER_REL = 1.60
DARK_DIFF_MIN = 40

ALPHA = 0.3


def _tune_params(params):
    if hasattr(cv2.aruco, "CORNER_REFINE_SUBPIX"):
        params.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX

    params.adaptiveThreshWinSizeMin = 3
    params.adaptiveThreshWinSizeMax = 53
    params.adaptiveThreshWinSizeStep = 4
    params.adaptiveThreshConstant = 7

    params.minMarkerPerimeterRate = 0.02
    params.maxMarkerPerimeterRate = 4.0

    params.polygonalApproxAccuracyRate = 0.05

    params.perspectiveRemovePixelPerCell = 8

    params.maxErroneousBitsInBorderRate = 0.5
    params.errorCorrectionRate = 0.8
    return params


def build_detector():
    aruco_dict = cv2.aruco.getPredefinedDictionary(ARUCO_DICT)
    if hasattr(cv2.aruco, "ArucoDetector"):
        params = _tune_params(cv2.aruco.DetectorParameters())
        detector = cv2.aruco.ArucoDetector(aruco_dict, params)
        return ("new", detector)
    params = _tune_params(cv2.aruco.DetectorParameters_create())
    return ("old", (aruco_dict, params))


def detect_markers(api, detector, gray):
    if api == "new":
        return detector.detectMarkers(gray)
    aruco_dict, params = detector
    return cv2.aruco.detectMarkers(gray, aruco_dict, parameters=params)


def marker_geometry(corners):
    c = corners.reshape(4, 2).astype(np.float32)
    side = float(np.mean([np.linalg.norm(c[(i + 1) % 4] - c[i]) for i in range(4)]))
    center = c.mean(axis=0)
    src = np.array([[-0.5, 0.5], [0.5, 0.5], [0.5, -0.5], [-0.5, -0.5]], dtype=np.float32)
    H = cv2.getPerspectiveTransform(src, c)
    Hinv = np.linalg.inv(H)
    return side, center, Hinv


def to_marker_units(Hinv, px, py):
    q = Hinv @ np.array([px, py, 1.0])
    return q[0] / q[2], q[1] / q[2]


def find_holes(gray, side):
    blur = cv2.GaussianBlur(gray, (7, 7), 1.5)
    circles = cv2.HoughCircles(
        blur, cv2.HOUGH_GRADIENT, dp=1.2,
        minDist=int(side * CIRCLE_MIN_DIST_REL),
        param1=HOUGH_PARAM1, param2=HOUGH_PARAM2,
        minRadius=int(side * CIRCLE_R_MIN_REL),
        maxRadius=int(side * CIRCLE_R_MAX_REL),
    )
    if circles is None:
        return []
    return [tuple(v) for v in np.round(circles[0]).astype(int)]


def inside_marker(x, y, center, side):
    return (abs(x - center[0]) < side * MARKER_EXCLUDE_REL and
            abs(y - center[1]) < side * MARKER_EXCLUDE_REL)


def screw_present(gray, x, y, r):
    center_mask = np.zeros(gray.shape, dtype=np.uint8)
    cv2.circle(center_mask, (x, y), int(r * CENTER_REL), 255, -1)

    ring_mask = np.zeros(gray.shape, dtype=np.uint8)
    cv2.circle(ring_mask, (x, y), int(r * RING_OUTER_REL), 255, -1)
    cv2.circle(ring_mask, (x, y), int(r * RING_INNER_REL), 0, -1)

    center_vals = gray[center_mask == 255].astype(np.float32)
    ring_vals = gray[ring_mask == 255].astype(np.float32)
    if center_vals.size == 0 or ring_vals.size == 0:
        return False

    return (ring_vals.mean() - center_vals.mean()) > DARK_DIFF_MIN


def draw_status(frame, x, y, r, present, ux, uy):
    color = (0, 255, 0) if present else (0, 0, 255)
    label = "OK" if present else "MISSING"
    cv2.circle(frame, (x, y), r, color, 4)
    cv2.putText(frame, label, (x - 40, y - r - 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2, cv2.LINE_AA)
    cv2.putText(frame, "%.2f,%.2f" % (ux, uy), (x - 40, y + r + 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1, cv2.LINE_AA)


def main():
    api, detector = build_detector()

    cap = cv2.VideoCapture(CAM_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)

    if not cap.isOpened():
        print("Camera not opened. Try a different CAM_INDEX (0, 1, ...).")
        return

    win = "Presence Check"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, WINDOW_W, WINDOW_H)

    smoothed = {}
    frame_count = 0
    print("Presence check running. Press 'q' in the window to quit.")

    while True:
        ok, frame = cap.read()
        if not ok:
            print("Frame grab failed.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, _ = detect_markers(api, detector, gray)

        frame_count += 1
        report_now = (frame_count % 15 == 0)

        if ids is not None:
            for marker_corners, marker_id in zip(corners, ids.flatten()):
                mid = int(marker_id)
                pts = marker_corners.reshape(4, 2).astype(np.float32)

                if mid not in smoothed:
                    smoothed[mid] = pts.copy()
                else:
                    smoothed[mid] = ALPHA * pts + (1 - ALPHA) * smoothed[mid]
                sm = smoothed[mid].reshape(1, 4, 2)

                cv2.aruco.drawDetectedMarkers(frame, [sm], np.array([[mid]]))

                side, center, Hinv = marker_geometry(sm)
                if Hinv is None:
                    continue

                ok_count = 0
                missing_count = 0

                for x, y, r in find_holes(gray, side):
                    if inside_marker(x, y, center, side):
                        continue
                    present = screw_present(gray, x, y, r)
                    ux, uy = to_marker_units(Hinv, x, y)
                    draw_status(frame, x, y, r, present, ux, uy)
                    if present:
                        ok_count += 1
                    else:
                        missing_count += 1

                if report_now:
                    total = ok_count + missing_count
                    print("Marker ID %d | holes: %d | OK: %d | MISSING: %d"
                          % (mid, total, ok_count, missing_count))
        elif report_now:
            print("No marker detected.")

        cv2.imshow(win, frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
