try:
    from src.config.settings import settings
 
    class SupabaseClient:
        def __init__(self):
            try:
                from supabase import create_async_client
 
                if settings.supabase_url and settings.supabase_service_key:
                    self.client = create_async_client(
                        supabase_url=settings.supabase_url,
                        supabase_key=settings.supabase_service_key,
                    )
                else:
                    self.client = None
            except ImportError:
                self.client = None
 
    supabase = SupabaseClient()
except ImportError:
    # Config not available, provide stub
    class SupabaseClient:
        def __init__(self):
            try:
                from supabase import create_async_client
 
                if settings.supabase_url and settings.supabase_service_key:
                    self.client = create_async_client(
                        supabase_url=settings.supabase_url,
                        supabase_key=settings.supabase_service_key,
                    )
                    self.s3_client = self.client.storage.to_anon_client()
                else:
                    self.client = None
                    self.s3_client = None
            except ImportError:
                self.client = None
                self.s3_client = None
 
    supabase = SupabaseClient()

