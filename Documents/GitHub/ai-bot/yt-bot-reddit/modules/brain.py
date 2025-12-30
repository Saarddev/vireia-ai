import os
import json
import random
import requests
from google import genai
from google.genai import types

# --- CONFIGURATION ---
client = genai.Client(api_key="AIzaSyD498KKhciKAR-6HoRrHa1XKKtTwhjcabE") 

# List of subreddits to rotate through
TARGET_SUBREDDITS = [
    "confessions", 
    "tifu", 
    "TrueOffMyChest", 
    "entitledparents", 
    "AmItheAsshole",
    "scarystories"
]

HISTORY_FILE = "history.json"

def load_history():
    """Loads the list of previously used Reddit Post IDs."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_to_history(post_id):
    """Saves a new Post ID to history so we don't repeat it."""
    history = load_history()
    if post_id not in history:
        history.append(post_id)
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f)

def get_fresh_post():
    """
    Randomly selects a subreddit, fetches posts, and ensures 
    we haven't used the specific post ID before.
    """
    # Try up to 5 times to find a fresh subreddit/post combo
    for _ in range(5):
        subreddit = random.choice(TARGET_SUBREDDITS)
        print(f"🕵️ Checking r/{subreddit} for fresh stories...")
        
        url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit=30"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        try:
            r = requests.get(url, headers=headers)
            if r.status_code != 200: continue

            data = r.json()
            posts = data['data']['children']
            
            # Load history to compare
            used_ids = load_history()

            valid_posts = []
            for p in posts:
                post_data = p['data']
                
                # Filter Logic:
                # 1. Must be text
                # 2. Must be decent length (200-3000 chars)
                # 3. MUST NOT BE IN HISTORY
                if (not post_data.get('is_video', False) 
                    and 'selftext' in post_data
                    and 200 < len(post_data['selftext']) < 3500
                    and post_data['id'] not in used_ids):
                    
                    valid_posts.append(post_data)

            if valid_posts:
                # Found fresh posts! Pick one.
                selected = random.choice(valid_posts)
                print(f"   ✅ Found fresh story: {selected['title']}")
                return selected, subreddit

        except Exception as e:
            print(f"   ⚠️ Scrape error on r/{subreddit}: {e}")
            continue
    
    return None, None

def generate_script(subreddit_arg=None):
    """
    Main entry point. Ignores subreddit_arg if we are in auto-mode.
    """
    # 1. Find a post we haven't done before
    post, subreddit = get_fresh_post()
    
    if not post: 
        print("❌ Could not find any fresh stories after multiple attempts.")
        return None

    title = post['title']
    author = post['author']
    original_text = post['selftext']
    post_id = post['id']
    
    # 2. Generate Fake Stats
    ups = random.randint(2000, 65000)
    comments = random.randint(100, 5000)
    def fmt_num(n): return f"{n/1000:.1f}k" if n > 1000 else str(n)
    stats_str = f"⬆️ {fmt_num(ups)}   💬 {fmt_num(comments)}"

    # 3. Rewrite with Gemini
    print(f"🧠 Rewriting: '{title}'...")
    prompt = f"""
    You are a viral TikTok scriptwriter. 
    Rewrite this Reddit story to be spoken in exactly 50-60 seconds (approx 140-160 words).
    
    ORIGINAL TITLE: {title}
    ORIGINAL STORY: {original_text}
    
    CONSTRAINTS:
    1. Maintain the "I" perspective.
    2. Make the first sentence a massive hook.
    3. Remove fluff, keep the drama.
    4. Output ONLY the raw rewritten text. No markdown.
    """

    try:
        response = client.models.generate_content(
            model='gemini-3-flash-preview', 
            contents=prompt,
            config=types.GenerateContentConfig(
                safety_settings=[
                    types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="BLOCK_NONE"),
                    types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="BLOCK_NONE"),
                ]
            )
        )

        if not response.text: return None
        rewritten_text = response.text.strip().replace('*', '').replace('"', '')

        # 4. SAVE TO HISTORY (Important!)
        save_to_history(post_id)

        return {
            "title": title,
            "author": f"u/{author}",
            "subreddit": f"r/{subreddit}",
            "stats": stats_str, 
            "text": rewritten_text
        }

    except Exception as e:
        print(f"❌ Gemini Error: {e}")
        return None