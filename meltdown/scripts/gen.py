import json
import time
import platform
import urllib.request

def main(api):
    api.prompt("Generating live system and network report...", generator=True)
    sys_info = platform.system()
    sys_rel = platform.release()
    sys_ver = platform.version()
    api.generator_insert(f"## System Information\n\n")
    api.sleep(500)
    api.generator_insert(f"- **OS:** {sys_info} {sys_rel}\n")
    api.sleep(300)
    api.generator_insert(f"- **Version:** {sys_ver}\n")
    api.sleep(300)
    machine = platform.machine()
    proc = platform.processor()
    api.generator_insert(f"- **Machine:** {machine}\n")
    api.sleep(300)
    api.generator_insert(f"- **Processor:** {proc}\n\n")
    api.sleep(500)
    api.generator_insert("## Network Data (Hacker News Top 3)\n\n")
    api.generator_insert("Fetching top stories...\n\n")
    url = "https://hacker-news.firebaseio.com/v0/topstories.json"
    req = urllib.request.urlopen(url)
    data = req.read()
    stories = json.loads(data)

    for i in range(3):
        story_id = stories[i]
        story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
        story_req = urllib.request.urlopen(story_url)
        story_data = story_req.read()
        story = json.loads(story_data)
        title = story.get("title", "No Title")
        link = story.get("url", "")
        score = story.get("score", 0)
        api.generator_insert(f"{i+1}. **[{title}]({link})** (Score: {score})\n")
        api.sleep(800)

    api.generator_insert("\n**Report complete!**")
    api.generator_end()