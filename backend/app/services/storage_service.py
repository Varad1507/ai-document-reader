from supabase import create_client
from app.config import settings

supabase = create_client(
    settings.supabase_url,
    settings.supabase_key
)

BUCKET_NAME = "documents"

def upload_file(
    file_bytes: bytes,
    file_path: str,
    content_type: str = "application/pdf"
):
    result = supabase.storage.from_(BUCKET_NAME).upload(
        file_path,
        file_bytes,
        {
            "content-type": content_type,
            "upsert": "false"
        }
    )
    
    return result