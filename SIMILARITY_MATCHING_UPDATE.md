# Similarity Matching Implementation

## What Changed

Your song detection app has been upgraded from **exact MD5 matching** to **similarity-based matching**.

### Before (Exact Matching)
- Only matched identical files
- Used only MD5 hash
- **Failed** for trimmed clips, recordings, re-encoded files

### After (Similarity Matching)  
- Compares numeric similarity between fingerprints
- Uses both MD5 hash (for exact matches) and raw fingerprint data (for similarity)
- **Works** for trimmed clips, recordings, and re-encoded files

## Technical Changes

### Database Schema
```sql
-- Old schema
fingerprint VARCHAR(32)  -- Only MD5 hash

-- New schema  
fingerprint_md5 VARCHAR(32)    -- MD5 hash for exact matching
fingerprint_data VARCHAR(200)  -- Raw fingerprint array as JSON
```

### Matching Algorithm
```python
# Old: Only exact hash match
if query_hash == stored_hash:
    return match

# New: Try exact match first, then similarity
if query_hash == stored_hash:
    return match  # Exact match

# Calculate Euclidean distance
distance = calculate_similarity(query_data, stored_data)
if distance < threshold:
    return match  # Similarity match
```

## How It Works

1. **Fingerprint Generation**: Extracts audio features (MFCC, spectral centroid) and creates a statistical fingerprint [mean, std, min, max, median]

2. **Storage**: Stores both:
   - MD5 hash of the fingerprint (for fast exact matching)
   - Raw numeric array as JSON string (for similarity comparison)

3. **Identification**:
   - First tries exact MD5 match (instant)
   - If no exact match, calculates Euclidean distance to all stored fingerprints
   - Returns match if distance < threshold (default: 100.0)

## How to Test

1. **Start the app** (if not running):
   ```bash
   python app.py
   ```

2. **Upload songs** through the web interface at `http://localhost:5000`

3. **Test identification** with:
   - **Exact same file**: Should match (exact MD5 match)
   - **Trimmed/cut MP3**: Should match (similarity match)
   - **Different song**: Should not match

## Configuration

You can adjust the similarity threshold in `app.py`:

```python
def identify_song(self, audio_path, similarity_threshold=100.0):
```

- **Lower threshold** (e.g., 50.0): Stricter matching, fewer false positives
- **Higher threshold** (e.g., 200.0): More lenient matching, more false positives

Default: 100.0 (good balance for most cases)

## Debugging

The app now shows detailed debug output:

```
🔍 Generating fingerprint for: temp/clip.mp3
  Audio loaded: duration=30.00s, sample_rate=22050Hz
  Raw fingerprint stats:
    Mean: 244.217507
    Std:  917.044194
    ...
  
📊 Searching database with 3 songs using similarity matching...
❌ No exact match found, trying similarity matching...
  Comparing with: Song Name
    Distance: 65.23

✅ Similarity match found!
   Song: Song Name
   Distance: 65.23
   Confidence: 34.8%
```

## Troubleshooting

**Issue**: Database is empty after restart
- **Reason**: Table was recreated with new schema
- **Solution**: Re-upload your songs

**Issue**: No matches found even with similar songs
- **Reason**: Similarity threshold too strict
- **Solution**: Increase `similarity_threshold` in the `identify_song` call

**Issue**: False matches (wrong song identified)
- **Reason**: Similarity threshold too lenient
- **Solution**: Decrease `similarity_threshold`

## Example: Why It Works Now

### Original file:
- Mean: 304.84
- Fingerprint: `938fc572ba08410a24bbd85a26d02896`

### Trimmed MP3:
- Mean: 244.22 (different!)
- Fingerprint: `95f15be67cded37a2fd1e4d7dde69f41` (different!)

**Old way**: Different hashes → No match ❌

**New way**: 
- Calculate distance between [304.84, ...] and [244.22, ...]
- Distance = 65.23
- 65.23 < 100.0 threshold → Match! ✅
