from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()
engine = create_engine(os.getenv('DATABASE_URL'))

with engine.connect() as conn:
    # Check columns
    result = conn.execute(text("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name='song_fingerprints' 
        ORDER BY ordinal_position
    """))
    
    print("Database columns:")
    for row in result:
        print(f"  {row[0]}: {row[1]}")
    
    # Check count
    result = conn.execute(text("SELECT COUNT(*) FROM song_fingerprints"))
    count = result.scalar()
    print(f"\nTotal songs in database: {count}")
    
    # Show songs
    if count > 0:
        result = conn.execute(text("SELECT id, song_name, LEFT(fingerprint_data, 50) as fp_sample FROM song_fingerprints"))
        print("\nSongs:")
        for row in result:
            print(f"  ID: {row[0]}, Name: {row[1]}")
            print(f"    Fingerprint data: {row[2]}...")

print("\nDone!")
