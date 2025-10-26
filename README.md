# 🎵 Song Detection App

A Python-based song identification application similar to Shazam, using audio fingerprinting to identify songs from audio clips.

## Features

- 🎤 **Identify Songs**: Upload an audio clip to identify matching songs in the database
- 📤 **Upload Songs**: Add new songs to your database with audio fingerprinting
- 📚 **Song Management**: View and manage all registered songs
- 🌐 **Web Interface**: Beautiful, modern web UI for easy interaction
- 🔍 **Audio Fingerprinting**: Uses chroma features and hashing for efficient matching

## Prerequisites

- Python 3.8 or higher
- FFmpeg (for audio processing)

### Install FFmpeg

**Windows:**
```bash
# Using chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

**Mac:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

## Installation

1. Set up PostgreSQL database (see [setup_database.md](setup_database.md)):
   - Local PostgreSQL, or
   - Supabase (recommended for beginners), or
   - Other cloud PostgreSQL provider

2. Configure environment:
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your database connection string
DATABASE_URL=postgresql://user:password@localhost:5432/songdetector
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the application:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

## How to Use

### Adding Songs to Database

1. Click on the "Add Song to Database" card
2. Click or drag an audio file (MP3, WAV, M4A, etc.)
3. Optionally enter a song name
4. Click "Upload Song"
5. The song is now fingerprinted and added to the database

### Identifying Songs

1. Click on the "Identify Song" card
2. Upload an audio clip from the song you want to identify
3. Click "Identify Song"
4. The app will search the database and display the result

### Managing Songs

- View all registered songs in the "Registered Songs" section
- Delete songs by clicking the "Delete" button
- Refresh the list at any time

## How It Works

1. **Fingerprinting**: When you upload a song, the app:
   - Loads the audio file
   - Extracts chroma features (music-like frequency analysis)
   - Creates a hash (fingerprint) from these features

2. **Identification**: When you submit an audio clip:
   - Generates a fingerprint from the clip
   - Searches the database for matching fingerprints
   - Returns the identified song name

3. **Storage**: Fingerprints are stored in the `fingerprints/` directory as a pickle file

## API Endpoints

- `GET /` - Web interface
- `POST /upload` - Upload and index a new song
- `POST /identify` - Identify a song from audio clip
- `GET /songs` - List all registered songs
- `DELETE /delete/<fingerprint>` - Delete a song

## File Structure

```
.
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── templates/
│   └── index.html             # Web interface
├── uploads/                    # Uploaded audio files
├── fingerprints/               # Fingerprint database
└── temp/                       # Temporary query files
```

## Limitations

- Currently uses exact matching (works best with full audio files from the database)
- Limited to songs in your local database
- Performance may vary with audio quality and format
- Best results with clear, noise-free audio

## Future Enhancements

- Fuzzy matching for partial audio clips
- Better fingerprinting algorithm (e.g., Dejavu-style)
- Web audio recording support
- Real-time audio stream identification
- Database integration (SQLite/PostgreSQL)
- Search by artist, genre, etc.

## Troubleshooting

**Audio file not loading:**
- Ensure FFmpeg is installed and in your PATH
- Check audio file format is supported (MP3, WAV, M4A, etc.)

**Song not found:**
- Make sure the song exists in the database
- Try uploading the song first before identifying
- Check audio quality (may affect fingerprint matching)

**Import errors:**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Use a virtual environment to avoid conflicts

## License

MIT License - Feel free to use and modify!

## Credits

Built with:
- Flask (Web framework)
- Librosa (Audio analysis)
- NumPy & SciPy (Signal processing)
- Flask-CORS (Cross-origin support)
