import json
import os
import socket
from PIL import Image, ImageChops, ImageStat

SOCKET_PATH = "/tmp/mpvsocket"
FRAME_PATH = "/tmp/live_frame.jpg"
PREV_FRAME = "/tmp/prev_frame.jpg"

# Launch mpv like:
# mpv --input-ipc-server=/tmp/mpvsocket /path/to/the/movie.mp4


def send_mpv_command(command_list):
    if not os.path.exists(SOCKET_PATH):
        raise FileNotFoundError(f"Socket not found at {SOCKET_PATH}. Is Haruna/mpv running?")

    client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)

    try:
        client.connect(SOCKET_PATH)
        payload = json.dumps({"command": command_list}) + "\n"
        client.sendall(payload.encode("utf-8"))
        response_bytes = client.recv(4096)
        response = json.loads(response_bytes.decode("utf-8"))
        return response
    finally:
        client.close()


def grab_current_frame(output_path=FRAME_PATH, include_subtitles=True):
    flag = "subtitles" if include_subtitles else "video"

    if os.path.exists(output_path):
        os.remove(output_path)

    res = send_mpv_command(["screenshot-to-file", output_path, flag])

    if res.get("error") == "success":
        return output_path
    else:
        raise RuntimeError(f"Failed to capture screenshot: {res.get('error')}")


def calculate_visual_delta(img1_path, img2_path):
    if not os.path.exists(img1_path) or not os.path.exists(img2_path):
        return 1.0

    img1 = Image.open(img1_path).convert("L").resize((32, 32))
    img2 = Image.open(img2_path).convert("L").resize((32, 32))
    diff = ImageChops.difference(img1, img2)
    stat = ImageStat.Stat(diff)
    avg_diff = stat.mean[0] / 255.0
    return avg_diff


def main(api):
    api.sleep(1000)

    while True:
        if os.path.exists(FRAME_PATH):
            if os.path.exists(PREV_FRAME):
                os.remove(PREV_FRAME)

            os.rename(FRAME_PATH, PREV_FRAME)

        frame = grab_current_frame()
        delta = calculate_visual_delta(frame, PREV_FRAME)

        if delta > 0.02:
            api.prompt(
                "Make a commentary about this movie I'm watching as the bro with fine taste that you are, this specific frame of the movie, not the movie in general, what is happening? what is funny? what do you think about it? how do you react? Make it a short paragraph, pretend we've been watching this movie for a while, emulate casual human commentary. Don't talk about 'frames' or 'this shot', I just want the comment in the moment, pretend you're sitting next to me watching the movie. Don't be like 'yo, dude' just say the commentary. Avoid saying 'dude' and such.",
                show_prompt=False,
                files=[frame],
                no_history=True,
            )

        api.sleep(15_000)
