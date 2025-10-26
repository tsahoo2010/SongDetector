from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import librosa
import numpy as np
from pydub import AudioSegment
import hashlib
import json
from pathlib import Path
import shutil
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Index
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
QUERY_TEMP = 'temp'

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(QUERY_TEMP, exist_ok=True)

# Database Configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost:5432/songdetector')
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)

# Database Model
class SongFingerprint(Base):
    __tablename__ = 'song_fingerprints'
    
    id = Column(Integer, primary_key=True)
    fingerprint_md5 = Column(String(32), unique=True, nullable=False, index=True)  # For exact matching
    fingerprint_data = Column(String(200), nullable=False)  # Raw array as string
    song_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Index for faster lookups
    __table_args__ = (
        Index('idx_fingerprint', 'fingerprint_md5'),
    )
    
    def __repr__(self):
        return f"<SongFingerprint {self.song_name}>"

# Create tables
Base.metadata.create_all(engine)

class SongDetector:
    def __init__(self):
        self.db = SessionLocal()
    
    def __del__(self):
        """Close database session"""
        if hasattr(self, 'db'):
            self.db.close()
    
    def generate_fingerprint(self, audio_path, debug=False):
        """Generate audio fingerprint using MFCC (Mel-frequency cepstral coefficients) features"""
        try:
            # Load audio file
            y, sr = librosa.load(audio_path, duration=30)  # First 30 seconds
            if debug:
                print(f"  Audio loaded: duration={len(y)/sr:.2f}s, sample_rate={sr}Hz")
            
            # Extract MFCC features (represents timbre/tonal characteristics)
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            
            # Also extract spectral features (represents pitch characteristics)
            spectral = librosa.feature.spectral_centroid(y=y, sr=sr)
            
            # Combine features into one array
            features = np.concatenate([mfcc.flatten(), spectral.flatten()])
            
            # Create a statistical fingerprint (mean, std, min, max)
            # This makes it more robust to small variations in audio
            fingerprint_data = np.array([
                np.mean(features),
                np.std(features),
                np.min(features),
                np.max(features),
                np.median(features)
            ])
            
            if debug:
                print(f"  Raw fingerprint stats:")
                print(f"    Mean: {fingerprint_data[0]:.6f}")
                print(f"    Std:  {fingerprint_data[1]:.6f}")
                print(f"    Min:  {fingerprint_data[2]:.6f}")
                print(f"    Max:  {fingerprint_data[3]:.6f}")
                print(f"    Median: {fingerprint_data[4]:.6f}")
            
            # Hash the fingerprint data
            fingerprint = hashlib.md5(fingerprint_data.tobytes()).hexdigest()
            
            if debug:
                print(f"  Full MD5 hash: {fingerprint}")
            
            # Return both hash and raw data
            return fingerprint, fingerprint_data.tolist()  # Convert to list for JSON serialization
        except Exception as e:
            print(f"Error generating fingerprint: {e}")
            return None, None
    
    def calculate_similarity(self, data1, data2):
        """Calculate Euclidean distance between two fingerprint arrays"""
        if not data1 or not data2:
            return float('inf')
        data1_array = np.array(data1) if isinstance(data1, list) else np.array(json.loads(data1))
        data2_array = np.array(data2) if isinstance(data2, list) else np.array(json.loads(data2))
        return np.linalg.norm(data1_array - data2_array)
    
    def save_fingerprint(self, audio_file, song_name):
        """Save fingerprint to database"""
        try:
            fingerprint, fingerprint_data = self.generate_fingerprint(audio_file)
            if fingerprint and fingerprint_data:
                # Store fingerprint data as JSON string
                fp_data_str = json.dumps(fingerprint_data)
                
                # Check if fingerprint already exists
                existing = self.db.query(SongFingerprint).filter_by(fingerprint_md5=fingerprint).first()
                if existing:
                    return False, "Fingerprint already exists in database"
                
                # Create new record
                song_fp = SongFingerprint(
                    fingerprint_md5=fingerprint,
                    fingerprint_data=fp_data_str,
                    song_name=song_name,
                    file_path=audio_file
                )
                self.db.add(song_fp)
                self.db.commit()
                return True, "Song uploaded successfully"
            return False, "Failed to generate fingerprint"
        except Exception as e:
            self.db.rollback()
            print(f"Error saving fingerprint: {e}")
            return False, f"Database error: {str(e)}"
    
    def identify_song(self, audio_path, similarity_threshold=700.0):
        """Identify a song from audio clip using similarity matching"""
        try:
            print(f"🔍 Generating fingerprint for: {audio_path}")
            query_fingerprint, query_data = self.generate_fingerprint(audio_path, debug=True)
            if not query_fingerprint or not query_data:
                print("❌ Failed to generate fingerprint")
                return None
            
            print(f"🔑 Generated fingerprint: {query_fingerprint}")
            print(f"📊 Searching database with {self.count_songs()} songs using similarity matching...")
            
            # Try exact match first
            exact_match = self.db.query(SongFingerprint).filter_by(fingerprint_md5=query_fingerprint).first()
            if exact_match:
                print(f"✅ Exact match found: {exact_match.song_name}")
                return exact_match.song_name
            
            # No exact match, try similarity matching
            print("❌ No exact match found, trying similarity matching...")
            all_songs = self.db.query(SongFingerprint).all()
            
            best_match = None
            best_distance = float('inf')
            
            for song in all_songs:
                stored_data = json.loads(song.fingerprint_data)
                distance = self.calculate_similarity(query_data, stored_data)
                
                print(f"  Comparing with: {song.song_name}")
                print(f"    Distance: {distance:.2f}")
                
                if distance < best_distance:
                    best_distance = distance
                    best_match = song
            
            # Check if best match is within threshold
            if best_match and best_distance < similarity_threshold:
                confidence = (1 - (best_distance / similarity_threshold)) * 100
                print(f"\n✅ Similarity match found!")
                print(f"   Song: {best_match.song_name}")
                print(f"   Distance: {best_distance:.2f}")
                print(f"   Confidence: {confidence:.1f}%")
                return best_match.song_name
            else:
                print(f"\n❌ No match found within threshold (threshold: {similarity_threshold})")
                if best_match:
                    print(f"   Closest match: {best_match.song_name} (distance: {best_distance:.2f})")
                return None
        except Exception as e:
            print(f"Error identifying song: {e}")
            return None
    
    def count_songs(self):
        """Count total songs in database"""
        try:
            return self.db.query(SongFingerprint).count()
        except Exception as e:
            print(f"Error counting songs: {e}")
            return 0
    
    def list_songs(self):
        """List all registered songs"""
        try:
            songs = self.db.query(SongFingerprint).all()
            return [{'id': song.id, 'name': song.song_name, 'fingerprint': song.fingerprint_md5} 
                    for song in songs]
        except Exception as e:
            print(f"Error listing songs: {e}")
            return []
    
    def delete_song(self, fingerprint):
        """Delete a song from database"""
        try:
            song = self.db.query(SongFingerprint).filter_by(fingerprint_md5=fingerprint).first()
            if song:
                self.db.delete(song)
                self.db.commit()
                return True, song.song_name
            return False, None
        except Exception as e:
            self.db.rollback()
            print(f"Error deleting song: {e}")
            return False, None

detector = SongDetector()

@app.route('/')
def index():
    return send_file('templates/index.html')

@app.route('/upload', methods=['POST'])
def upload_song():
    """Upload a song to the database"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    song_name = request.form.get('name', file.filename)
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save uploaded file
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    
    # Generate and save fingerprint
    success, message = detector.save_fingerprint(filepath, song_name)
    
    if success:
        return jsonify({'message': message})
    else:
        return jsonify({'error': message}), 500

@app.route('/identify', methods=['POST'])
def identify_song():
    """Identify a song from audio clip"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # Save query file
    filepath = os.path.join(QUERY_TEMP, file.filename)
    file.save(filepath)
    
    # Identify song
    result = detector.identify_song(filepath)
    
    # Clean up temp file
    os.remove(filepath)
    
    if result:
        return jsonify({'song': result})
    else:
        return jsonify({'song': None, 'message': 'Song not found in database'})

@app.route('/songs', methods=['GET'])
def list_songs():
    """List all registered songs"""
    songs = detector.list_songs()
    return jsonify({'songs': songs})

@app.route('/delete/<path:fingerprint>', methods=['DELETE'])
def delete_song(fingerprint):
    """Delete a song from the database"""
    success, song_name = detector.delete_song(fingerprint)
    if success:
        return jsonify({'message': f'Song "{song_name}" deleted'})
    return jsonify({'error': 'Song not found'}), 404

if __name__ == '__main__':
    print("🎵 Starting Song Detection App...")
    print(f"📁 Database: {detector.count_songs()} songs loaded")
    print("🗄️  Using PostgreSQL database")
    app.run(debug=True, host='0.0.0.0', port=5000)
