# How to Test SongDetector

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
