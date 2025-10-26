#!/usr/bin/env python3
"""
Test Database Setup Helper for SongDetector

This script helps you set up a test database with sample audio files.
Since we cannot download copyrighted music, this script provides instructions
and creates the necessary directory structure.
"""

import os
import shutil

def create_test_structure():
    """Create the necessary directories for testing"""
    
    # Create a test audio directory
    test_dir = "test_audio"
    os.makedirs(test_dir, exist_ok=True)
    
    print("=" * 60)
    print("🎵 SongDetector Test Database Setup")
    print("=" * 60)
    print()
    print("To test the SongDetector app, you need to:")
    print()
    print("1. Add some audio files to the 'test_audio' folder")
    print("   - Supported formats: MP3, WAV, M4A, FLAC")
    print("   - You can use songs from your music library")
    print()
    print("2. Start the app:")
    print("   python app.py")
    print()
    print("3. In the web interface:")
    print("   a) Upload each song using 'Add Song to Database'")
    print("   b) Name the songs (e.g., 'Bohemian Rhapsody - Queen')")
    print("   c) Once uploaded, try identifying songs using 'Identify Song'")
    print()
    print("4. To test identification:")
    print("   - Upload a 10-30 second clip from one of your uploaded songs")
    print("   - The app should identify the song")
    print()
    print("=" * 60)
    print()
    print("📁 Test audio folder created: test_audio/")
    print()
    print("Copy some audio files to this folder to get started!")
    print()

def create_sample_instructions():
    """Create instructions file"""
    
    instructions = """# How to Test SongDetector

## Prerequisites
- FFmpeg is installed (already done!)
- Python dependencies installed (already done!)

## Step 1: Add Test Songs
1. Find some audio files on your computer (MP3, WAV, M4A)
2. Copy them to the `test_audio` folder
3. Note: Only use music you own or have permission to use

## Step 2: Start the App
```bash
python app.py
```
Then open: http://localhost:5000

## Step 3: Upload Songs to Database
1. Go to "📤 Add Song to Database"
2. Click or drag an audio file from `test_audio` folder
3. Enter a song name (e.g., "Bohemian Rhapsody")
4. Click "Upload Song"
5. Repeat for 3-5 songs

## Step 4: Test Identification
1. Use a tool like Audacity or VLC to create a 10-30 second clip from one of your uploaded songs
2. Go to "🔍 Identify Song"
3. Upload the clip
4. Click "Identify Song"
5. It should identify the song!

## Tips for Best Results
- Use high-quality audio files (not low bitrate)
- Clear, noise-free audio works best
- Test with clips from different parts of the song
- The app analyzes the first 30 seconds of each song

## Troubleshooting
- If identification doesn't work, try uploading the exact same file you used for the database
- Ensure FFmpeg is in your PATH (may need to restart terminal)
- Check that audio files are valid and supported formats
"""
    
    with open("TESTING_INSTRUCTIONS.md", "w", encoding="utf-8") as f:
        f.write(instructions)
    
    print("📝 Created TESTING_INSTRUCTIONS.md with detailed instructions")

if __name__ == "__main__":
    create_test_structure()
    create_sample_instructions()
    print("✅ Setup complete!")
    print()
    print("Next steps:")
    print("1. Add audio files to test_audio/ folder")
    print("2. Run: python app.py")
    print("3. Follow the instructions in TESTING_INSTRUCTIONS.md")
