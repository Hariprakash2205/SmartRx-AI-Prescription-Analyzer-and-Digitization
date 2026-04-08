# prescriptions/vision/posture_detection.py

def analyze_posture(shoulder_alignment, back_angle):
    """
    Dummy posture analysis logic.
    In real implementation, values come from MediaPipe.
    """

    if shoulder_alignment < 10 and back_angle < 10:
        return {
            "status": "GOOD",
            "message": "Your walking posture is correct. Keep it up!"
        }

    return {
        "status": "BAD",
        "message": (
            "Your posture needs correction. "
            "Keep your back straight and shoulders aligned."
        )
    }
