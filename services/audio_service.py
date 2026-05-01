import os
import asyncio
import edge_tts

# 1. Define the async worker function
async def _generate_audio_async(text, voice, output_file):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_file)

def generate_voice_note(text, language, note_id):
    """
    Generates Audio using Edge TTS Native Python Library.
    """
    try:
        if not text or len(text.strip()) == 0: 
            print("❌ Audio Error: Text is empty.")
            return None

        # 2. Setup Absolute Paths
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        static_dir = os.path.join(base_dir, 'static')
        if not os.path.exists(static_dir): 
            os.makedirs(static_dir)

        # 3. Voice Selection
        # Ensure these match valid edge-tts voices
        voice_map = {
        'english': 'en-ZA-LeahNeural',
        'afrikaans': 'af-ZA-AdriNeural',
        'zulu': 'zu-ZA-ThandoNeural',
        'xhosa': 'xh-ZA-ZolaNeural',   # ← This exists! Use correct code
        }
        selected_voice = voice_map.get(language.lower().strip(), 'en-ZA-LeahNeural')
        
        filename = f"voice_note_{note_id}.mp3"
        filepath = os.path.join(static_dir, filename)

        print(f"🎤 Generating Audio ({selected_voice})...")

        # 4. Run the Async function synchronously
        # This wrapper prevents the loop errors
        try:
            asyncio.run(_generate_audio_async(text, selected_voice, filepath))
        except RuntimeError as e:
            # Fallback for environments with existing loops (like Jupyter/some servers)
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_generate_audio_async(text, selected_voice, filepath))
            loop.close()

        # 5. Verify Success
        if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
            print(f"✅ Audio saved: {filename}")
            return filename
        else:
            print("❌ Audio file was not created (File missing).")
            return None

    except Exception as e:
        print(f"❌ Audio Generation Failed: {e}")
        return None