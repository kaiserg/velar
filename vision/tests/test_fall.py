from velar_vision.fall import (
    FallConfig,
    FallDetector,
    Keypoint,
    Posture,
    classify,
    torso_angle_deg,
)

CONFIG = FallConfig(hold_seconds=20, grace_seconds=5, recover_seconds=10)


def person(shoulders: tuple[float, float], hips: tuple[float, float], visibility=1.0):
    keypoints = [Keypoint(0.5, 0.5, 0.0)] * 33
    keypoints[11] = Keypoint(shoulders[0] - 0.02, shoulders[1], visibility)
    keypoints[12] = Keypoint(shoulders[0] + 0.02, shoulders[1], visibility)
    keypoints[23] = Keypoint(hips[0] - 0.02, hips[1], visibility)
    keypoints[24] = Keypoint(hips[0] + 0.02, hips[1], visibility)
    return keypoints


STANDING = person(shoulders=(0.5, 0.3), hips=(0.5, 0.6))
LYING = person(shoulders=(0.3, 0.8), hips=(0.6, 0.82))


def test_angle_standing_and_lying():
    assert torso_angle_deg(STANDING) < 10
    assert torso_angle_deg(LYING) > 80


def test_aspect_ratio_changes_the_angle():
    diagonal = person(shoulders=(0.4, 0.4), hips=(0.5, 0.5))
    assert round(torso_angle_deg(diagonal, aspect_ratio=1.0)) == 45
    assert torso_angle_deg(diagonal, aspect_ratio=16 / 9) > 55


def test_classify():
    assert classify(STANDING, CONFIG) is Posture.UPRIGHT
    assert classify(LYING, CONFIG) is Posture.DOWN
    hidden = person(shoulders=(0.3, 0.8), hips=(0.6, 0.82), visibility=0.1)
    assert classify(hidden, CONFIG) is Posture.UNKNOWN
    assert classify([], CONFIG) is Posture.UNKNOWN


def test_alerts_once_after_hold_time():
    detector = FallDetector(CONFIG)
    assert not detector.update(0, [STANDING])
    alerts = [detector.update(t, [LYING]) for t in range(1, 60)]
    assert alerts.count(True) == 1
    assert alerts.index(True) == 20  # t=21, twenty seconds after going down at t=1


def test_brief_stumble_does_not_alert():
    detector = FallDetector(CONFIG)
    for t in range(0, 10):
        assert not detector.update(t, [LYING])
    for t in range(10, 60):
        assert not detector.update(t, [STANDING])


def test_short_detection_gap_keeps_counting():
    detector = FallDetector(CONFIG)
    for t in range(0, 10):
        detector.update(t, [LYING])
    for t in range(10, 14):  # the model loses the person for four seconds
        detector.update(t, [])
    assert any(detector.update(t, [LYING]) for t in range(14, 25))


def test_long_gap_resets_the_count():
    detector = FallDetector(CONFIG)
    for t in range(0, 15):
        detector.update(t, [LYING])
    for t in range(15, 25):
        detector.update(t, [])
    assert not any(detector.update(t, [LYING]) for t in range(25, 40))


def test_rearms_after_recovery():
    detector = FallDetector(CONFIG)
    first = [detector.update(t, [LYING]) for t in range(0, 30)]
    assert first.count(True) == 1
    for t in range(30, 45):
        detector.update(t, [STANDING])
    second = [detector.update(t, [LYING]) for t in range(45, 80)]
    assert second.count(True) == 1


def test_ignore_zone_covers_the_sofa():
    sofa = (0.4, 0.7, 0.8, 0.95)
    detector = FallDetector(CONFIG, ignore_zones=[sofa])
    assert not any(detector.update(t, [LYING]) for t in range(0, 60))


def test_one_person_down_among_several():
    detector = FallDetector(CONFIG)
    assert any(detector.update(t, [STANDING, LYING]) for t in range(0, 30))
