import asyncio
import os
import shutil

# Import modules
from modules.brain import generate_script
from modules.asset_manager import AssetManager
from modules.audio import AudioEngine
from modules.composer import Composer

def clean_cache():
    """Safely deletes temporary files."""
    print("🧹 Cleaning up temporary files...")
    folders_to_clean = [
        os.path.join(os.getcwd(), "assets", "temp"),
        os.path.join(os.getcwd(), "assets", "video_clips"),
        os.path.join(os.getcwd(), "assets", "audio_clips") 
    ]

    for folder in folders_to_clean:
        if not os.path.exists(folder): continue
        if "assets" not in folder: continue

        for filename in os.listdir(folder):
            file_path = os.path.join(folder, filename)
            try:
                if os.path.isfile(file_path) or os.path.islink(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f"   ❌ Delete failed: {e}")
    print("✨ Workspace clean!")

async def main():
    print("🚀 STARTING AUTOMATED SLUDGE BOT...")

    # ---------------------------------------------------------
    # 1. BRAIN: Auto-Select Fresh Story
    # ---------------------------------------------------------
    script_data = generate_script() 
    
    if not script_data:
        print("❌ Script generation failed.")
        return

    # ---------------------------------------------------------
    # 2. AUDIO: Generate Voiceover
    # ---------------------------------------------------------
    print("🗣️ Generating Voiceover...")
    audio_engine = AudioEngine()
    audio_path = os.path.join(os.getcwd(), "assets", "temp", "story_audio.mp3")
    
    await audio_engine.generate_file(script_data['text'], audio_path)

    if not os.path.exists(audio_path):
        print("❌ Audio generation failed.")
        return

    # ---------------------------------------------------------
    # 3. VISUALS: Get Random Background (From List)
    # ---------------------------------------------------------
    print("🎞️ Fetching Background Video...")
    asset_manager = AssetManager()
    
    # Randomly picks one of your videos (slime/soap)
    bg_video = asset_manager.get_random_background()
    
    if not bg_video:
        print("❌ Background video download failed.")
        return

    # ---------------------------------------------------------
    # 4. COMPOSER: Render Final Video
    # ---------------------------------------------------------
    composer = Composer()
    
    # --- FILENAME LOGIC ---
    raw_title = script_data['title']
    
    # Keep only letters, numbers, spaces, hyphens, and underscores
    clean_title = "".join([c for c in raw_title if c.isalnum() or c in " _-"])
    
    # Replace spaces with underscores and limit to 60 chars to avoid OS errors
    safe_title = clean_title.replace(" ", "_")[:60]
    
    filename = f"{safe_title}.mp4"
    # ----------------------
    
    output = await composer.render_reddit_video(script_data, bg_video, audio_path, filename)

    if output:
        print("\n" + "="*30)
        print(f"✨ DONE! Video saved to: {output}")
        print("="*30 + "\n")
        
        if os.name == 'nt': os.startfile(output)
        
        # clean_cache() 
    else:
        print("❌ Video composition failed.")

if __name__ == "__main__":
    asyncio.run(main())