from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import json, os

VALID_USERNAME = "GoogleReviewTest"
VALID_PASSWORD = "TestPass123"

STREAM_URLS = [
    "https://test-streams.mux.dev/x36xhzz/url_6/193039199_mp4_h264_aac_hq_7.m3u8",
    "https://test-streams.mux.dev/pts_shift/master.m3u8",
    "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",
]

CHANNEL_NAMES = [
    "Test Stream 1 - Mux HLS HQ",
    "Test Stream 2 - PTS Shift",
    "Test Stream 3 - Mux HLS",
]

MOVIE_URLS = [
    "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
    "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/Sintel.mp4",
]

MOVIE_NAMES = [
    "Test Movie 1 - Big Buck Bunny",
    "Test Movie 2 - Sintel",
]


class M3uMockHandler(BaseHTTPRequestHandler):
    def send_json(self, obj, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())

    def send_m3u(self):
        lines = ["#EXTM3U"]
        for i, (name, url) in enumerate(zip(CHANNEL_NAMES, STREAM_URLS)):
            lines.append(
                f'#EXTINF:-1 tvg-id="live{i+1}" tvg-name="{name}" '
                f'tvg-logo="" group-title="Test Live",{name}'
            )
            lines.append(url)
        for i, (name, url) in enumerate(zip(MOVIE_NAMES, MOVIE_URLS)):
            lines.append(
                f'#EXTINF:-1 tvg-id="movie{i+1}" tvg-name="{name}" '
                f'tvg-logo="" group-title="Test Movies",{name}'
            )
            lines.append(url)
        content = "\n".join(lines)
        self.send_response(200)
        self.send_header("Content-Type", "application/x-mpegurl; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def send_plain_m3u(self):
        lines = ["#EXTM3U"]
        for i, (name, url) in enumerate(zip(CHANNEL_NAMES, STREAM_URLS)):
            lines.append(f'#EXTINF:-1,{name}')
            lines.append(url)
        content = "\n".join(lines)
        self.send_response(200)
        self.send_header("Content-Type", "application/x-mpegurl; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def check_auth(self, params):
        user = params.get("username", [""])[0]
        pwd = params.get("password", [""])[0]
        return user == VALID_USERNAME and pwd == VALID_PASSWORD

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        path = parsed.path

        # ✅ 0. /all.m3u → M3U كامل بدون مصادقة (للاستخدام في خانة M3U)
        if path == "/all.m3u":
            self.send_m3u()
            return

        # ✅ 1. /player_api.php → M3U كامل (لأن التطبيق يعامله كـ XC لكنه يريد M3U)
        if path == "/player_api.php":
            self.send_m3u()
            return

        # ✅ 2. /get.php أو /playlist.m3u أو /m3u أو / → M3U كامل
        if path in ("/get.php", "/get", "/playlist.m3u", "/m3u", "/"):
            if params and not self.check_auth(params):
                self.send_response(401)
                self.end_headers()
                self.wfile.write(b"Unauthorized")
                return
            self.send_m3u()
            return

        # ✅ 3. /channels.m3u → قنوات فقط (بدون أفلام)
        if path == "/channels.m3u":
            self.send_plain_m3u()
            return

        # ✅ 4. /live/{user}/{pass}/{id}.m3u8 → 302 إلى Mux HLS
        if path.startswith("/live/"):
            parts = path.strip("/").split("/")
            if len(parts) >= 4:
                username = parts[1]
                password = parts[2]
                stream_file = parts[3]
                if username != VALID_USERNAME or password != VALID_PASSWORD:
                    self.send_response(401)
                    self.end_headers()
                    self.wfile.write(b"Unauthorized")
                    return
                try:
                    stream_id = int(stream_file.split(".")[0]) - 1
                except:
                    stream_id = 0
                if 0 <= stream_id < len(STREAM_URLS):
                    target = STREAM_URLS[stream_id]
                else:
                    target = STREAM_URLS[0]
                self.send_response(302)
                self.send_header("Location", target)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                return

        # ✅ 5. /movie/{user}/{pass}/{id}.mp4 → 302 إلى MP4
        if path.startswith("/movie/"):
            parts = path.strip("/").split("/")
            if len(parts) >= 4:
                username = parts[1]
                password = parts[2]
                stream_file = parts[3]
                if username != VALID_USERNAME or password != VALID_PASSWORD:
                    self.send_response(401)
                    self.end_headers()
                    self.wfile.write(b"Unauthorized")
                    return
                try:
                    movie_id = int(stream_file.split(".")[0]) - 1
                except:
                    movie_id = 0
                if 0 <= movie_id < len(MOVIE_URLS):
                    target = MOVIE_URLS[movie_id]
                else:
                    target = MOVIE_URLS[0]
                self.send_response(302)
                self.send_header("Location", target)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                return

        # ✅ 6. أي مسار آخر → M3U كامل (افتراضي)
        self.send_m3u()

    def log_message(self, format, *args):
        pass


port = int(os.environ.get("PORT", 8000))
HTTPServer(("0.0.0.0", port), M3uMockHandler).serve_forever()
