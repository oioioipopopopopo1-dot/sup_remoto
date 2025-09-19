from flask import Response, Blueprint, request
import cv2

camera_bp = Blueprint('camera_bp', __name__)

def gen_frames(rtsp_url):
    cap = cv2.VideoCapture(rtsp_url)
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@camera_bp.route('/video_feed')
def video_feed():
    rtsp_url = request.args.get('rtsp_url')
    if not rtsp_url:
        return "No camera selected", 400
    return Response(gen_frames(rtsp_url), mimetype='multipart/x-mixed-replace; boundary=frame')