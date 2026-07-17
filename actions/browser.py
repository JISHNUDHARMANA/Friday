import webbrowser
import subprocess
import os
import json
from pathlib import Path

PREFERRED_BROWSER = "default"
CONFIG_PATH = Path(__file__).parent.parent / "config.json"

# Register Brave browser if installed
brave_paths = [
    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
    r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe")
]
for p in brave_paths:
    if os.path.exists(p):
        webbrowser.register('brave', None, webbrowser.BackgroundBrowser(p))
        break

# Register Chrome browser if installed
chrome_paths = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
]
for p in chrome_paths:
    if os.path.exists(p):
        webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(p))
        break

def load_config():
    global PREFERRED_BROWSER
    if CONFIG_PATH.is_file():
        try:
            with open(CONFIG_PATH, "r") as f:
                config = json.load(f)
                PREFERRED_BROWSER = config.get("preferred_browser", "default")
        except:
            PREFERRED_BROWSER = "default"
    else:
        PREFERRED_BROWSER = "default"

def save_config():
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump({"preferred_browser": PREFERRED_BROWSER}, f)
    except Exception as e:
        print(f"[Config Save Error] {e}")

# Load config on module load
load_config()

def set_preferred_browser(browser_name):
    global PREFERRED_BROWSER
    name = browser_name.lower().strip()
    if "brave" in name:
        PREFERRED_BROWSER = "brave"
    elif "chrome" in name:
        PREFERRED_BROWSER = "chrome"
    else:
        PREFERRED_BROWSER = "default"
    save_config()
    return f"I've switched your preferred browser to {PREFERRED_BROWSER}."

def open_url(url, browser=None):
    if browser:
        set_preferred_browser(browser)
        
    if not url.startswith("http"):
        url = "https://" + url
    
    try:
        # Find the executable path for Brave or Chrome
        exe_path = None
        if PREFERRED_BROWSER == "brave":
            for p in brave_paths:
                if os.path.exists(p):
                    exe_path = p
                    break
        elif PREFERRED_BROWSER == "chrome":
            for p in chrome_paths:
                if os.path.exists(p):
                    exe_path = p
                    break
        
        if exe_path:
            # Launch the browser with the autoplay policy flag to play sound instantly
            cmd = f'start "" "{exe_path}" --autoplay-policy=no-user-gesture-required "{url}"'
            subprocess.Popen(cmd, shell=True)
            return f"Opening {url}."
        else:
            if PREFERRED_BROWSER != "default":
                webbrowser.get(PREFERRED_BROWSER).open(url)
            else:
                webbrowser.open(url)
            return f"Opening {url}."
    except Exception as e:
        webbrowser.open(url)
        return f"Opening {url} using default browser."

def google_search(query, browser=None):
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    open_url(url, browser=browser)
    return f"Searching Google for {query}."

def youtube_search(query, browser=None):
    url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    open_url(url, browser=browser)
    return f"Searching YouTube for {query}."

def youtube_play(query, browser=None):
    import urllib.request
    import urllib.parse
    import re
    
    video_url = None
    try:
        query_encoded = urllib.parse.quote(query)
        search_url = f"https://www.youtube.com/results?search_query={query_encoded}"
        
        req = urllib.request.Request(
            search_url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        
        with urllib.request.urlopen(req, timeout=5) as response:
            html = response.read().decode('utf-8')
            
        video_ids = re.findall(r"watch\?v=(\S{11})", html)
        if video_ids:
            video_url = f"https://www.youtube.com/watch?v={video_ids[0]}&autoplay=1"
    except Exception as e:
        print(f"[YouTube Play Direct Error] {e}")
        
    if video_url:
        open_url(video_url, browser=browser)
        return f"Playing {query} on YouTube."
    else:
        # Fallback to search results page
        url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        open_url(url, browser=browser)
        return f"Playing {query} on YouTube (using fallback search)."

def open_website(site, browser=None):
    sites = {
        "youtube": "https://youtube.com",
        "google": "https://google.com",
        "github": "https://github.com",
        "gmail": "https://mail.google.com",
        "whatsapp": "https://web.whatsapp.com",
        "instagram": "https://instagram.com",
        "twitter": "https://twitter.com",
        "linkedin": "https://linkedin.com",
        "netflix": "https://netflix.com",
        "spotify": "https://open.spotify.com",
        "chatgpt": "https://chat.openai.com",
    }
    
    site = site.lower().strip()
    
    if site in sites:
        open_url(sites[site], browser=browser)
        return f"Opening {site}."
    else:
        return open_url(site, browser=browser)
