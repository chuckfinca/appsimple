"""Links to a piece in Dotto: the page someone without the app sees, and the files by which iPhones and Android phones know the links are the app's."""
import csv
import re
from pathlib import Path
from urllib.parse import quote, urlencode

APPLE_APP = "3E5665FPU5.io.appsimple.dotto"
ANDROID_APP = "io.appsimple.dotto"
# Of the keys the Android app is signed with. Google Play's own is added once the app has been uploaded there.
ANDROID_KEY_FINGERPRINTS = ["44:ED:D0:12:AE:51:E7:82:FD:C8:FF:83:FF:83:EA:26:42:0B:85:26:AA:F4:F4:25:60:1E:18:B4:83:AD:37:52"]
LINKS = "/dotto/play/"
PIECE_NAME = re.compile(r"[a-z0-9-]{1,100}")

# Set once Dotto is on sale: the number in its App Store address, and whether it is on Google Play.
APP_STORE_ID = None
IS_ON_GOOGLE_PLAY = False

with open(Path(__file__).parent / "dotto_pieces.tsv", encoding="utf-8", newline="") as table:
    PIECES = {row["file"]: row for row in csv.DictReader(table, delimiter="\t", quoting=csv.QUOTE_NONE)}


def apple_association():
    return {
        "applinks": {"details": [{"appIDs": [APPLE_APP], "components": [{"/": f"{LINKS}*"}]}]},
        "appclips": {"apps": [f"{APPLE_APP}.Clip"]},
    }


def android_association():
    return [{
        "relation": ["delegate_permission/common.handle_all_urls"],
        "target": {"namespace": "android_app", "package_name": ANDROID_APP, "sha256_cert_fingerprints": ANDROID_KEY_FINGERPRINTS},
    }]


def lesson_words(measures, mute, speed):
    """What a lesson link sets up. Not which measures: the link counts them from the first, and the page may print other numbers."""
    parts = []
    if measures and re.fullmatch(r"\d{1,4}-\d{1,4}", measures):
        parts.append("a passage to repeat")
    if mute in ("left", "right"):
        parts.append("right hand" if mute == "left" else "left hand")
    if speed and re.fullmatch(r"\d{1,3}", speed) and speed != "100":
        parts.append(f"{speed}% speed")
    return ", ".join(parts)


def google_play_address(link):
    """Google Play hands the referrer to the app after the install, which then opens the piece."""
    referrer = urlencode({"dotto_link": link})
    return f"https://play.google.com/store/apps/details?id={ANDROID_APP}&referrer={quote(referrer, safe='')}"
