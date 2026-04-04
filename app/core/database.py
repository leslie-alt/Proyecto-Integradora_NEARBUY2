# core/database.py
# Cliente de Supabase para el backend de NearBuy
# Usa service_role_key para bypasear RLS en operaciones administrativas

from supabase import create_client, Client
from app.core.config import config

# ---------------------------------------------------------------
# Cliente ADMINISTRATIVO (service_role_key)
# Úsalo en todos los servicios del backend
# Bypasea RLS — tiene acceso total a todas las tablas
# NUNCA expongas esta key en el frontend
# ---------------------------------------------------------------
supabase: Client = create_client(
    config.supabase_url,
    config.supabase_service_role_key
)

# ---------------------------------------------------------------
# Cliente PÚBLICO (anon_key)
# Reservado para operaciones que deben respetar RLS
# Por ejemplo: validar tokens de usuarios, auth flows
# ---------------------------------------------------------------
# supabase_public: Client = create_client(
#     config.supabase_url,
#     config.supabase_key
# )