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
    "https://test-streams.mux.dev/x36xhzz/url_6/193039199_mp4_h264_aac_hq_7.m3u8",
    "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8",
]

MOVIE_NAMES = [
    "Test Movie 1 - Big Buck Bunny",
    "Test Movie 2 - Sintel",
]

# ---- XC Categories ----
LIVE_CATEGORIES = [
    {"category_id": "1", "category_name": "Test Live", "parent_id": 0},
]
VOD_CATEGORIES = [
    {"category_id": "10", "category_name": "Test Movies", "parent_id": 0},
]
SERIES_CATEGORIES = [
    {"category_id": "20", "category_name": "Test Series", "parent_id": 0},
]

# ---- XC Streams ----
def build_live_streams():
    streams = []
    for i, (name, url) in enumerate(zip(CHANNEL_NAMES, STREAM_URLS)):
        streams.append({
            "num": i + 1,
            "name": name,
            "stream_type": "live",
            "stream_id": i + 1,
            "stream_icon": "",
            "epg_channel_id": f"live{i+1}",
            "added": "1704067200",
            "category_id": "1",
            "custom_sid": "",
            "tv_archive": 0,
            "direct_source": url,
            "tv_archive_duration": 0,
        })
    return streams

def build_vod_streams():
    streams = []
    for i, (name, url) in enumerate(zip(MOVIE_NAMES, MOVIE_URLS)):
        streams.append({
            "num": i + 1,
            "name": name,
            "stream_type": "movie",
            "stream_id": 100 + i + 1,
            "stream_icon": "",
            "rating": "0",
            "rating_5based": 0,
            "added": "1704067200",
            "category_id": "10",
            "container_extension": "mp4",
            "custom_sid": "",
            "direct_source": url,
        })
    return streams

def build_series():
    # سلسلة واحدة تجريبية
    return [
        {
            "num": 1,
            "name": "Test Series 1",
            "series_id": 200,
            "cover": "",
            "plot": "Test series",
            "cast": "",
            "director": "",
            "genre": "Test",
            "releaseDate": "2024-01-01",
            "last_modified": "1704067200",
            "rating": "0",
            "rating_5based": 0,
            "backdrop_path": [],
            "youtube_trailer": "",
            "episode_run_time": "0",
            "category_id": "20",
        }
    ]

def build_series_info(series_id):
    return {
        "seasons": [
            {"season_number": 1, "name": "Season 1", "cover": "", "cover_big": ""}
        ],
        "info": {
            "name": "Test Series 1",
            "cover": "",
            "plot": "Test series",
            "cast": "",
            "director": "",
            "genre": "Test",
            "releaseDate": "2024-01-01",
            "last_modified": "1704067200",
            "rating": "0",
        },
        "episodes": {
            "1": [
                {
                    "id": "3001",
                    "episode_num": 1,
                    "title": "Episode 1",
                    "container_extension": "mp4",
                    "info": {
                        "movie_image": "",
                        "plot": "Episode 1",
                        "duration_secs": 0,
                        "duration": "00:00:00",
                        "rating": 0,
                    },
                    "custom_sid": "",
                    "added": "1704067200",
                    "season": 1,
                    "direct_source": MOVIE_URLS[0],
                }
            ]
        },
    }


class M3uMockHandler(BaseHTTPRequestHandler):
    # ---- Helpers ----
    def send_json(self, obj, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode("utf-8"))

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
            lines.append(f"#EXTINF:-1,{name}")
            lines.append(url)
        content = "\n".join(lines)
        self.send_response(200)
        self.send_header("Content-Type", "application/x-mpegurl; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content.encode("utf-8"))

    def send_unauthorized(self):
        self.send_response(401)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(b"Unauthorized")

    def send_redirect(self, target):
        self.send_response(302)
        self.send_header("Location", target)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def check_auth(self, params):
        user = params.get("username", [""])[0]
        pwd = params.get("password", [""])[0]
        return user == VALID_USERNAME and pwd == VALID_PASSWORD

    # ---- XC API handlers ----
    def handle_player_api(self, params):
        if not self.check_auth(params):
            self.send_unauthorized()
            return

        action = params.get("action", [""])[0]

        # 1) authentication (بدون action)
        if not action:
            self.send_json({
                "user_info": {
                    "username": VALID_USERNAME,
                    "password": VALID_PASSWORD,
                    "message": "Welcome",
                    "auth": 1,
                    "status": "Active",
                    "exp_date": "1893456000",  # 2030-01-01
                    "is_trial": "0",
                    "active_cons": "1",
                    "created_at": "1704067200",
                    "max_connections": "1",
                    "allowed_output_formats": ["m3u8", "ts"],
                },
                "server_info": {
                    "url": "m3umockhandler.onrender.com",
                    "port": "443",
                    "https_port": "443",
                    "server_protocol": "https",
                    "rtmp_port": "1935",
                    "timezone": "UTC",
                    "timestamp_now": 1798250975,
                    "time_now": "2026-12-26 03:09:35",
                },
            })
            return

        # 2) get_live_categories
        if action == "get_live_categories":
            self.send_json(LIVE_CATEGORIES)
            return

        # 3) get_vod_categories
        if action == "get_vod_categories":
            self.send_json(VOD_CATEGORIES)
            return

        # 4) get_series_categories
        if action == "get_series_categories":
            self.send_json(SERIES_CATEGORIES)
            return

        # 5) get_live_streams
        if action == "get_live_streams":
            self.send_json(build_live_streams())
            return

        # 6) get_vod_streams
        if action == "get_vod_streams":
            self.send_json(build_vod_streams())
            return

        # 7) get_series
        if action == "get_series":
            self.send_json(build_series())
            return

        # 8) get_series_info
        if action == "get_series_info":
            series_id = params.get("series_id", ["200"])[0]
            self.send_json(build_series_info(series_id))
            return

        # 9) get_vod_info
        if action == "get_vod_info":
            vod_id = params.get("vod_id", ["101"])[0]
            self.send_json({
                "info": {
                    "movie_image": "",
                    "plot": "Test movie",
                    "cast": "",
                    "director": "",
                    "genre": "Test",
                    "releaseDate": "2024-01-01",
                    "rating": "0",
                    "duration_secs": 0,
                    "duration": "00:00:00",
                },
                "movie_data": {
                    "stream_id": vod_id,
                    "name": MOVIE_NAMES[0],
                    "added": "1704067200",
                    "category_id": "10",
                    "container_extension": "mp4",
                    "custom_sid": "",
                    "direct_source": MOVIE_URLS[0],
                },
            })
            return

        # 10) get_short_epg / get_simple_data_table (اختياري)
        if action in ("get_short_epg", "get_simple_data_table"):
            self.send_json({"epg_listings": []})
            return

        # 11) أي action آخر → قائمة فارغة (بدلاً من 404)
        self.send_json([])

    # ---- Router ----
    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        path = parsed.path

        # 0) /all.m3u → M3U كامل بدون مصادقة
        if path == "/all.m3u":
            self.send_m3u()
            return

        # 1) /player_api.php → XC API (JSON) إذا كان هناك action أو مصادقة
        if path == "/player_api.php":
            self.handle_player_api(params)
            return

        # 2) /get.php, /get, /playlist.m3u, /m3u, / → M3U
        if path in ("/get.php", "/get", "/playlist.m3u", "/m3u", "/"):
            if params and not self.check_auth(params):
                self.send_unauthorized()
                return
            self.send_m3u()
            return

        # 3) /channels.m3u → قنوات فقط
        if path == "/channels.m3u":
            self.send_plain_m3u()
            return

        # 4) /live/{user}/{pass}/{id}.m3u8 → 302
        if path.startswith("/live/"):
            parts = path.strip("/").split("/")
            if len(parts) >= 4:
                username, password, stream_file = parts[1], parts[2], parts[3]
                if username != VALID_USERNAME or password != VALID_PASSWORD:
                    self.send_unauthorized()
                    return
                try:
                    stream_id = int(stream_file.split(".")[0]) - 1
                except Exception:
                    stream_id = 0
                target = STREAM_URLS[stream_id] if 0 <= stream_id < len(STREAM_URLS) else STREAM_URLS[0]
                self.send_redirect(target)
                return

        # 5) /movie/{user}/{pass}/{id}.mp4 → 302
        if path.startswith("/movie/"):
            parts = path.strip("/").split("/")
            if len(parts) >= 4:
                username, password, stream_file = parts[1], parts[2], parts[3]
                if username != VALID_USERNAME or password != VALID_PASSWORD:
                    self.send_unauthorized()
                    return
                try:
                    movie_id = int(stream_file.split(".")[0]) - 1
                except Exception:
                    movie_id = 0
                target = MOVIE_URLS[movie_id] if 0 <= movie_id < len(MOVIE_URLS) else MOVIE_URLS[0]
                self.send_redirect(target)
                return

        # 6) /series/{user}/{pass}/{id}.mp4 → 302 (اختياري)
        if path.startswith("/series/"):
            parts = path.strip("/").split("/")
            if len(parts) >= 4:
                username, password = parts[1], parts[2]
                if username != VALID_USERNAME or password != VALID_PASSWORD:
                    self.send_unauthorized()
                    return
                self.send_redirect(MOVIE_URLS[0])
                return

        # 7) أي مسار آخر → M3U كامل (افتراضي)
        self.send_m3u()

    def log_message(self, format, *args):
        # اطبع الطلبات لتسهيل التشخيص (يمكن تعطيلها لاحقاً)
        print(f"[M3U] {self.command} {self.path}")


port = int(os.environ.get("PORT", 8000))
print(f"[M3U] Starting server on port {port} ...")
HTTPServer(("0.0.0.0", port), M3uMockHandler).serve_forever()
