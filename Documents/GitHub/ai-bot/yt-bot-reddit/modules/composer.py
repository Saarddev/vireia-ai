import os
import random
import ffmpeg
from playwright.async_api import async_playwright

class Composer:
    def __init__(self):
        self.temp_dir = os.path.join(os.getcwd(), "assets", "temp")
        self.final_dir = os.path.join(os.getcwd(), "assets", "final")
        self.card_path = os.path.join(self.temp_dir, "reddit_card.png")
        
        os.makedirs(self.temp_dir, exist_ok=True)
        os.makedirs(self.final_dir, exist_ok=True)

        # 10 High-Quality Fallback Avatars (Robots, Monsters, & People)
        self.AVATAR_FALLBACKS = [
            "https://storage.googleapis.com/ai-sandbox-videofx/image/81c6236c-8744-4abf-9a73-5541c477cdd1?GoogleAccessId=labs-ai-sandbox-videoserver-prod@system.gserviceaccount.com&Expires=1767120598&Signature=KgCVFe%2Fvx2wqtcTcztr4xmDWG6FZXG%2BfQaa%2BATVhu3zPxvODLmVrfIXk9ZCWvQgPqX%2FBtWgrRSRbljp88FMMjH32QN8kwNvkIebD%2FF5BTFW%2F0PU6zrGVXqyOOnDmF%2BKMlRYeC1QdjYtcXXoDa9nuw9s56FnRBmmzh6W1Awd776USV%2FhF0pEsk4K2rD3zdVJl6kuzSabtmwuOLOW4r3oWRNWzQRTCz0tNsqOXcP9wY1jFesaeHs4wrI4jUbpLyXQJn7aXjV0KEUN1QmLQxl7T4sqR32Xs6%2B3zRd6TSDCa%2FQ7kyPuW1WxNtcUb6KZVb24kx84KoXV1wZk6nnKlToFPOg%3D%3D",
            "https://storage.googleapis.com/ai-sandbox-videofx/image/a7b953db-da5b-4142-923d-59bba405ab04?GoogleAccessId=labs-ai-sandbox-videoserver-prod@system.gserviceaccount.com&Expires=1767120598&Signature=WwIhxj8vHGqcNuoYo26G%2FwAYxeCeUxfb58amCQhSlktlxLndI0dAU2kX70fJYmaF5OxIlQhYc64cWn%2F1G7vclPPjMcgr%2FM6OmFgHNAlq2%2BilQgysbtntSP6YRcpEgO3gu1klgqMheH1K%2BcA1NNw9nrOz%2B7wpIWprIEm%2B4adDAKJYK8obMk9xo5avycwUwnrLvCzNw%2FTmvmxdXrAfOsqAhtTm%2BOpurQ8qiUjeeiJlVH3iTFu4aup85TSRldnRI1XQQSs4knyAHmeIv2lwhjtRND3HkgaeJJx1Pw5XSjqV1Qc%2BmwfS%2FtQF0b8XzxgzhfCKFaI7A9sHBdEElpDvPr9Z%2BQ%3D%3D",
            "https://api.dicebear.com/9.x/adventurer/svg?seed=Gizmo",
            "https://api.dicebear.com/9.x/micah/svg?seed=Bubba",
            "https://api.dicebear.com/9.x/notionists/svg?seed=Lola",
            "https://api.dicebear.com/9.x/avataaars/svg?seed=Jack",
            "https://api.dicebear.com/9.x/lorelei/svg?seed=Milo",
            "https://api.dicebear.com/9.x/big-ears/svg?seed=Rocky",
            "https://api.dicebear.com/9.x/thumbs/svg?seed=Buddy",
            "https://api.dicebear.com/9.x/pixel-art/svg?seed=Pixel"
        ]

    # =========================================================
    # 🎨 1. HTML CARD GENERATOR (With Fallback Avatars)
    # =========================================================
    async def render_html_card(self, title, author, subreddit):
        print("   🎨 Generating Reddit Card...")
        
        # --- Random Stats ---
        ups = random.randint(2000, 65000)
        comments = random.randint(100, 5000)
        def fmt_num(n): return f"{n/1000:.1f}k" if n > 1000 else str(n)
        stats_text = f"⬆️ {fmt_num(ups)}   💬 {fmt_num(comments)}"

        # --- Avatar Selection ---
        # 80% chance to use a unique random seed, 20% chance to use one of our reliable fallbacks
        if random.random() > 0.2:
            seed = random.randint(0, 999999)
            avatar_url = random.choice(self.AVATAR_FALLBACKS)
        else:
            avatar_url = random.choice(self.AVATAR_FALLBACKS)

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
            
            body {{
                margin: 0; padding: 0; width: 1080px; height: 1920px;
                background: transparent; display: flex;
                justify-content: center; align-items: center;
                font-family: 'Inter', sans-serif;
            }}
            
            .card {{
                background: white; width: 850px; padding: 50px;
                border-radius: 40px; box-shadow: 0 20px 60px rgba(0,0,0,0.4);
                display: flex; flex-direction: column; gap: 30px;
                margin-bottom: 200px; 
            }}
            
            .header {{ display: flex; align-items: center; gap: 25px; }}
            
            /* UPDATED AVATAR STYLING */
            .avatar {{
                width: 90px;
                height: 90px;
                border-radius: 50%;
                background: #f0f0f0;
                object-fit: cover;
                border: 3px solid #FF4500;
            }}
            
            .meta {{ display: flex; flex-direction: column; }}
            .username {{ font-size: 36px; font-weight: 800; color: #1A1A1B; display: flex; gap: 10px; }}
            .verified {{ color: #24A0ED; font-size: 32px; }}
            .stats-row {{ font-size: 24px; color: #787C7E; font-weight: 600; margin-top: 5px; }}
            .content {{ font-size: 52px; font-weight: 700; color: #1A1A1B; line-height: 1.3; letter-spacing: -0.5px; }}
            .footer {{ margin-top: 20px; border-top: 2px solid #edeff1; padding-top: 25px; font-size: 28px; color: #878A8C; }}
        </style>
        </head>
        <body>
            <div class="card">
                <div class="header">
                    <img class="avatar" src="{avatar_url}" onerror="this.src='https://api.dicebear.com/9.x/bottts-neutral/svg?seed=ErrorFallback'" />
                    
                    <div class="meta">
                        <div class="username">{author} <span class="verified">✔</span></div>
                        <div class="stats-row">{subreddit} • Now</div>
                    </div>
                </div>
                <div class="content">{title}</div>
                <div class="footer">{stats_text}</div>
            </div>
        </body>
        </html>
        """
        
        html_path = os.path.join(self.temp_dir, "card.html")
        with open(html_path, "w", encoding="utf-8") as f: f.write(html_content)
            
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page(viewport={'width': 1080, 'height': 1920})
                await page.goto(f"file://{html_path}")
                
                # Wait 1s for the external avatar image to load
                await page.wait_for_timeout(1000)
                
                await page.screenshot(path=self.card_path, omit_background=True)
                await browser.close()
            return self.card_path
        except Exception as e:
            print(f"❌ Playwright Error: {e}")
            return None

    # =========================================================
    # 📝 2. CAPTION GENERATOR
    # =========================================================
    def generate_srt(self, text, duration, srt_path):
        words = text.split()
        if not words or duration == 0: return None
        time_per_word = duration / len(words)
        with open(srt_path, 'w', encoding='utf-8') as f:
            for i, word in enumerate(words):
                start = i * time_per_word
                end = (i + 1) * time_per_word
                ms_start = int((start - int(start)) * 1000)
                ms_end = int((end - int(end)) * 1000)
                ts_start = f"00:00:{int(start)%60:02},{ms_start:03}"
                ts_end = f"00:00:{int(end)%60:02},{ms_end:03}"
                clean_word = word.upper().replace('<', '').replace('>', '')
                f.write(f"{i+1}\n{ts_start} --> {ts_end}\n{clean_word}\n\n")
        return srt_path

    # =========================================================
    # 🎬 3. RENDER FINAL VIDEO (STABLE FIX)
    # =========================================================
    async def render_reddit_video(self, script_data, video_paths, audio_path, output_filename="final_reddit.mp4"):
        print("🎬 Composing Reddit Video...")
        
        output_path = os.path.join(self.final_dir, output_filename)
        temp_visual_path = os.path.join(self.temp_dir, "temp_visual_silent.mp4")
        srt_path = os.path.join(self.temp_dir, "captions.srt")

        # Cleanup
        for f in [output_path, temp_visual_path]:
            if os.path.exists(f): os.remove(f)

        # 1. Probe Audio
        if not os.path.exists(audio_path): 
            print(f"❌ Critical Error: Audio file missing at {audio_path}")
            return None
        try:
            duration = float(ffmpeg.probe(audio_path)['format']['duration'])
            print(f"   ⏱️ Audio Duration: {duration}s")
        except: return None

        # 2. Assets
        card_image = await self.render_html_card(script_data['title'], script_data['author'], script_data['subreddit'])
        if not card_image: return None
        self.generate_srt(script_data['text'], duration, srt_path)

        # -----------------------------------------------------------------
        # STEP 1: RENDER SILENT VISUALS
        # -----------------------------------------------------------------
        print("   ⚙️ Step 1: Rendering Visuals (Silent)...")
        try:
            if isinstance(video_paths, str): video_paths = [video_paths]
            
            stream = ffmpeg.input(video_paths[0])
            
            # Simple scaling pipeline
            bg_stream = (
                stream
                .filter('scale', 1080, 1920, force_original_aspect_ratio='increase')
                .filter('crop', 1080, 1920)
            )

            # Card with Fade Out
            card_stream = ffmpeg.input(card_image, loop=1).filter('fade', t='out', st=5, d=1, alpha=1)

            # Overlay
            visual_stream = (
                bg_stream
                .setpts('PTS-STARTPTS')
                .overlay(card_stream, x=0, y=0, shortest=1)
            )

            # Output Silent Video - USING 't' arg
            runner = ffmpeg.output(
                visual_stream, 
                temp_visual_path, 
                vcodec='libx264', 
                preset='fast', 
                an=None, 
                t=duration
            )
            runner.run(overwrite_output=True, quiet=True)

        except ffmpeg.Error as e:
            print(f"❌ Step 1 Error: {e.stderr.decode() if e.stderr else str(e)}")
            return None

        # -----------------------------------------------------------------
        # STEP 2: MUXING + SUBTITLE POSITION FIX
        # -----------------------------------------------------------------
        print("   ⚙️ Step 2: Muxing Audio & Captions...")
        try:
            try: rel_srt = os.path.relpath(srt_path, os.getcwd()).replace("\\", "/")
            except: rel_srt = srt_path.replace("\\", "/").replace(":", "\\\\:")
            
            # Use MarginV=850 to keep subtitles below the center
            style = "Fontname=Arial Black,Fontsize=22,PrimaryColour=&H0000FFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Alignment=2,MarginV=100"

            input_video = ffmpeg.input(temp_visual_path)
            input_audio = ffmpeg.input(audio_path)

            video_with_subs = input_video.filter('subtitles', rel_srt, force_style=style)

            runner = ffmpeg.output(
                video_with_subs, 
                input_audio, 
                output_path, 
                vcodec='libx264', 
                acodec='aac', 
                audio_bitrate='192k',
                strict='experimental', 
                movflags='faststart',
                shortest=None
            )
            
            runner.run(overwrite_output=True, quiet=False)
            
            print(f"✅ FINAL VIDEO SAVED: {output_path}")
            return output_path

        except ffmpeg.Error as e:
            print(f"❌ Step 2 Error: {e.stderr.decode() if e.stderr else str(e)}")
            return None