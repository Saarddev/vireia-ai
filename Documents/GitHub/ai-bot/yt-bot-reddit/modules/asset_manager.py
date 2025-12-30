import os
import random
import yt_dlp

class AssetManager:
    def __init__(self):
        self.assets_dir = os.path.join(os.getcwd(), "assets", "video_clips")
        os.makedirs(self.assets_dir, exist_ok=True)

    # ---------------------------------------------------------
    # ⬇️ DOWNLOADER (Checks Cache First)
    # ---------------------------------------------------------
    def download_youtube_background(self, youtube_url, output_filename="background_yt.mp4"):
        """
        Downloads a YouTube video to use as background.
        Skips download if the file already exists.
        """
        output_path = os.path.join(self.assets_dir, output_filename)
        
        # 1. SIMPLE CHECK: If file exists and is not empty, use it.
        if os.path.exists(output_path) and os.path.getsize(output_path) > 1024:
            # print(f"   ✅ Cache Hit: {output_filename}") # Optional: Uncomment to see hits
            return output_path

        print(f"   ⬇️ Downloading: {output_filename}...")

        # 2. DOWNLOAD NEW
        ydl_opts = {
            'format': 'bestvideo[ext=mp4][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': output_path,
            'quiet': True,
            'no_warnings': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([youtube_url])
            
            # Verify download happened
            if os.path.exists(output_path):
                print(f"      ✅ Download complete: {output_path}")
                return output_path
            else:
                print("      ❌ Error: Download finished but file is missing.")
                return None
            
        except Exception as e:
            print(f"      ❌ YouTube Download Error: {e}")
            return None

    # ---------------------------------------------------------
    # 🎲 RANDOM VIDEO SELECTOR
    # ---------------------------------------------------------
    def get_random_background(self):
        """
        Iterates through a list of YouTube videos.
        Ensures they are downloaded.
        Returns ONE random file path.
        """
        # Add as many videos as you want here
        video_sources = [
            ("https://www.youtube.com/watch?v=XBIaqOm0RKQ", "bg_slime_asmr.mp4"),
            ("https://www.youtube.com/watch?v=JvI-02Q69ms", "bg_soap_cutting.mp4")
        ]
        
        print(f"🎞️ Checking background library ({len(video_sources)} videos)...")
        
        valid_paths = []
        
        # Loop through list and ensure all are downloaded/cached
        for url, filename in video_sources:
            path = self.download_youtube_background(url, filename)
            if path:
                valid_paths.append(path)
        
        if not valid_paths:
            print("❌ No background videos available.")
            return None
            
        # Pick one randomly
        selected = random.choice(valid_paths)
        print(f"   🎰 Selected Background: {os.path.basename(selected)}")
        return selected

    def get_background_videos(self, query, count=3):
        return []