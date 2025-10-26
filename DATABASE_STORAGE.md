# 🗄️ Database Storage - How SongDetector Stores Data

## Current Implementation: **NO DATABASE** - Using File Storage

The SongDetector app currently uses **file-based storage** instead of a traditional database.

## Storage Locations

### 1. Fingerprints (Main Database File)
```
Location: fingerprints/fingerprints.pkl
Format: Python Pickle binary file
```

**What's stored:**
- Python dictionary with fingerprint hash as key
- Each entry contains:
  ```python
  {
      'fingerprint_hash': {
          'name': 'Song Name',
          'path': 'path/to/uploaded/audio/file.mp3'
      }
  }
  ```

**Example in memory:**
```python
{
    'a1b2c3d4e5f6...': {
        'name': 'Bohemian Rhapsody',
        'path': 'uploads/queen_bohemian.mp3'
    },
    'f6e5d4c3b2a1...': {
        'name': 'Stairway to Heaven',
        'path': 'uploads/led_zeppelin_stairway.mp3'
    }
}
```

### 2. Audio Files
```
Location: uploads/
Format: Original audio files (MP3, WAV, M4A, etc.)
```

### 3. Temporary Files
```
Location: temp/
Format: Temporary uploaded audio clips for identification
Cleaned up: Automatically deleted after processing
```

## How It Works

### Saving Fingerprints (Lines 90-93):
```python
def save_fingerprints(self):
    """Save fingerprints to disk"""
    with open(os.path.join(FINGERPRINT_DB, 'fingerprints.pkl'), 'wb') as f:
        pickle.dump(self.fingerprints, f)
```

- Converts Python dictionary to binary format
- Writes to `fingerprints/fingerprints.pkl`
- **No SQL database** - just file I/O

### Loading Fingerprints (Lines 95-100):
```python
def load_fingerprints(self):
    """Load fingerprints from disk"""
    fp_file = os.path.join(FINGERPRINT_DB, 'fingerprints.pkl')
    if os.path.exists(fp_file):
        with open(fp_file, 'rb') as f:
            self.fingerprints = pickle.load(f)
```

- Reads binary file
- Converts back to Python dictionary
- Loads into memory when app starts

## In-Memory Storage

```python
class SongDetector:
    def __init__(self):
        self.fingerprints = {}  # Python dictionary in RAM
        self.load_fingerprints()  # Load from disk
```

**During runtime:** All fingerprints stored in a Python dictionary in RAM
**After app closes:** Persisted to `fingerprints.pkl` file

## Why This Approach?

### Pros ✅
- **Simple**: No database setup required
- **Fast**: Direct dictionary lookups in memory (O(1))
- **Self-contained**: Single file backup/restore
- **No dependencies**: No SQL, MongoDB, etc. needed
- **Perfect for small datasets**: Works great for testing/hundreds of songs

### Cons ❌
- **Limited scalability**: Loads all data into RAM (problems with 100,000+ songs)
- **No concurrent access**: File locking issues with multiple users
- **No queries**: Can't search by artist, genre, etc.
- **No transactions**: Risk of data corruption if app crashes during write
- **Single point of failure**: Lose the `.pkl` file = lose all data

## File Structure

```
SongDetector/
├── fingerprints/              # Storage directory
│   └── fingerprints.pkl      # Main database file
├── uploads/                  # Uploaded audio files
│   ├── song1.mp3
│   └── song2.mp3
├── temp/                     # Temporary files (auto-cleaned)
└── app.py                    # Main application
```

## Alternative: Using a Real Database

If you want to upgrade to a proper database, here are options:

### 1. SQLite (Recommended for upgrade)
```python
import sqlite3

# Store in SQLite database
conn = sqlite3.connect('songs.db')
cursor = conn.cursor()
cursor.execute('''
    CREATE TABLE IF NOT EXISTS songs (
        id INTEGER PRIMARY KEY,
        fingerprint TEXT UNIQUE,
        name TEXT,
        file_path TEXT,
        created_at TIMESTAMP
    )
''')
```

### 2. PostgreSQL/MySQL (Production)
- Use SQLAlchemy ORM
- Proper indexing for fast lookups
- Supports complex queries
- Concurrent access

### 3. MongoDB (NoSQL)
- Store fingerprints as JSON documents
- Easy to extend with metadata
- Good for flexible schemas

### 4. Redis (Fast Cache)
- Key-value store
- Extremely fast lookups
- Best for high-performance scenarios

## Current Data Flow

```
App Starts
    ↓
Load fingerprints from fingerprints.pkl
    ↓
Store in RAM (self.fingerprints dictionary)
    ↓
[User uploads song]
    ↓
Generate fingerprint
    ↓
Add to self.fingerprints
    ↓
Save to fingerprints.pkl immediately
    ↓
[User identifies song]
    ↓
Generate fingerprint
    ↓
Look up in self.fingerprints
    ↓
Return result
```

## Comparison

| Feature | Current (Pickle) | SQLite | PostgreSQL | MongoDB |
|---------|------------------|--------|------------|---------|
| Setup | ✅ Easy | ✅ Easy | ❌ Medium | ❌ Medium |
| Speed | ⚡⚡⚡ Very Fast | ⚡⚡ Fast | ⚡⚡ Fast | ⚡⚡ Fast |
| Scalability | ❌ Limited | ⚠️ Limited | ✅ Good | ✅ Good |
| Queries | ❌ No | ✅ Yes | ✅ Yes | ✅ Yes |
| Concurrent Users | ❌ No | ⚠️ Limited | ✅ Yes | ✅ Yes |
| Backup | ⚠️ Copy file | ✅ Easy | ✅ Easy | ✅ Easy |

## Summary

**Where fingerprints are stored:**
- **Disk**: `fingerprints/fingerprints.pkl` (pickle binary file)
- **Memory**: Python dictionary `self.fingerprints`

**No database like MySQL, PostgreSQL, or MongoDB is used** - just file I/O with Python's pickle module.

This works great for development and small-scale use, but for production with thousands of songs, you'd want to upgrade to a proper database!
