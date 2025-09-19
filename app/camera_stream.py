import cv2
from flask import Response, Blueprint, request

camera_bp = Blueprint('camera_bp', __name__)

def gen_frames(rtsp_url):
    cap = cv2.VideoCapture(rtsp_url)
    while True:
        success, frame = cap.read()
        if not success:
            break
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@camera_bp.route('/video_feed')
def video_feed():
    rtsp_url = request.args.get('rtsp_url')
    return Response(gen_frames(rtsp_url), mimetype='multipart/x-mixed-replace; boundary=frame')