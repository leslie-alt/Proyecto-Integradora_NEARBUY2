
from supabase import create_client, Client
from app.core.config import config

def get_supabase_client() -> Client:
    return create_client(config.supabase_url, config.supabase_key)

def get_supabase_admin_client() -> Client:
    """
    Retorna un cliente con la Service Role Key para operaciones administrativas (ej. bypass confirmación email).
    """
    if not config.supabase_service_role_key:
        raise ValueError("Error: SUPABASE_SERVICE_ROLE_KEY no encontrada en la configuración (.env)")
    return create_client(config.supabase_url, config.supabase_service_role_key)

def get_supabase_client_for_user(jwt: str) -> Client:
    """
    Cliente con JWT del usuario inyectado.
    Supabase RLS lo reconocerá como ese usuario específico.
    """
    client = create_client(config.supabase_url, config.supabase_key)
    client.postgrest.auth(jwt)
    return client