import time
from pathlib import Path
from apscheduler.schedulers.background import BackgroundScheduler
from database import get_db_connection  

UPLOAD_DIR = Path("uploads")

def cleanup_uploaded_files():
    # Deletes temporary resume files from the uploads folder every hour.
    print("🧹 Running scheduled temporary file cleanup...")
    if not UPLOAD_DIR.exists():
        return

    current_time = time.time()
    expiration_time = current_time - 600  

    deleted_count = 0
    for file_path in UPLOAD_DIR.iterdir():
        if file_path.is_file():
            # Check file modification time
            file_mtime = file_path.stat().st_mtime
            if file_mtime < expiration_time:
                try:
                    file_path.unlink()
                    deleted_count += 1
                except Exception as e:
                    print(f"❌ Failed to delete old file {file_path.name}: {e}")


def cleanup_database_job():
    # Removes stale jobs older than 30 days and clears any duplicate entries.
    print("🧹 Running scheduled database cleanup (stale & duplicate jobs)...")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Delete stale jobs older than 30 days
        cursor.execute("""
            DELETE FROM jobs 
            WHERE job_posted_at < NOW() - INTERVAL '30 days'
               OR (job_posted_at IS NULL AND created_at < NOW() - INTERVAL '30 days');
        """)
        stale_deleted = cursor.rowcount

        # Delete duplicate jobs using a safe self-join and comparing hashes
        cursor.execute("""
            DELETE FROM jobs a USING jobs b
            WHERE a.id > b.id 
            AND a.embedding_hash IS NOT NULL
            AND a.embedding_hash = b.embedding_hash;
        """)
        dupes_deleted = cursor.rowcount

        conn.commit()
        print(f"🧹 Cleanup complete. Removed {stale_deleted} stale jobs and {dupes_deleted} duplicate jobs.")
    except Exception as e:
        print(f"❌ Error during background database cleanup: {e}")
        if 'conn' in locals():
            conn.rollback()
    except Exception:
        pass
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals(): conn.close()


# Initialize the background scheduler
scheduler = BackgroundScheduler()

# Schedule tasks for the background scheduler to run while backend is running
scheduler.add_job(cleanup_database_job, "interval", hours=1)
scheduler.add_job(cleanup_uploaded_files, "interval", minutes=10)