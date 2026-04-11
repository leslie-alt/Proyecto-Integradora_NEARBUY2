"""
ia_service.py — Motor de recomendación NearBuy integrado al backend principal.
Basado en el trabajo original de recomendar.py (IA Backend).

Funcionalidades:
1. Recomendación híbrida: personal (>=3 pedidos) → global → tags
2. Tendencias: Top N productos más vendidos
3. Baja rotación: Productos con menor presencia en pedidos

El motor se inicializa como singleton y recarga datos cada 10 minutos
para no saturar Supabase con queries en cada request.
"""

import time
import pandas as pd
from difflib import get_close_matches
from fastapi import HTTPException
from app.core.supabase_client import get_supabase_admin_client

# ============================================================
# SINGLETON: Una sola instancia del motor en memoria
# ============================================================
_motor_instance = None
_last_reload = 0
RELOAD_INTERVAL = 600  # Recargar datos cada 10 minutos


class NearBuyRecommender:
    def __init__(self):
        self.df_detalles = pd.DataFrame()
        self.df_productos = pd.DataFrame()
        self.df_pedidos = pd.DataFrame()
        self.matriz_global = pd.DataFrame()
        self._cargar_datos()

    @staticmethod
    def _limpiar_nan(lista):
        def _safe(v):
            try:
                if pd.isna(v):
                    return None
            except (TypeError, ValueError):
                pass
            return v
        return [{k: _safe(v) for k, v in item.items()} for item in lista]

    # ------------------------------
    # ----------------------------
    # CARGA DE DATOS (idéntica al recomendar.py original)
    # ----------------------------------------------------------
    def _cargar_datos(self):
        """Carga datos de Supabase y hace el JOIN para reconstruir historial."""
        try:
            sb = get_supabase_admin_client()

            res_det = sb.table("detalle_pedido").select("id_pedido, id_producto").execute()
            res_prod = sb.table("productos").select("id, nombre, tags, descripcion, precio, stock, imagen_url").execute()
            res_ped = sb.table("pedidos").select("id, id_usuario").execute()

            raw_detalles = pd.DataFrame(res_det.data)
            self.df_productos = pd.DataFrame(res_prod.data)
            self.df_pedidos = pd.DataFrame(res_ped.data)

            # JOIN: detalles + pedidos para obtener id_usuario en cada detalle
            if not raw_detalles.empty and not self.df_pedidos.empty:
                self.df_detalles = raw_detalles.merge(
                    self.df_pedidos[['id', 'id_usuario']],
                    left_on='id_pedido',
                    right_on='id',
                    how='left'
                ).drop(columns=['id'])
            else:
                self.df_detalles = pd.DataFrame()

            # Preprocesamiento de productos
            if not self.df_productos.empty:
                self.df_productos['id'] = self.df_productos['id'].astype(int)
                self.df_productos['nombre_f'] = (
                    self.df_productos['nombre']
                    .fillna(self.df_productos['descripcion'])
                    .fillna('Producto')
                )
                self.df_productos['nombre_low'] = self.df_productos['nombre_f'].str.lower()
                self.df_productos['search_text'] = (
                    self.df_productos['nombre_low'] + " " +
                    self.df_productos['tags'].fillna('').str.lower()
                )

            # Matriz global de co-ocurrencia
            self.matriz_global = self._generar_matriz_segura(self.df_detalles)
            print("✅ [IA] Datos cargados correctamente.")

        except Exception as e:
            print(f"❌ [IA] Error al cargar datos: {e}")

    # ----------------------------------------------------------
    # MATRIZ DE CO-OCURRENCIA
    # ----------------------------------------------------------
    def _generar_matriz_segura(self, df):
        if df.empty or len(df) < 2:
            return pd.DataFrame()
        pares = df.merge(df, on='id_pedido', suffixes=('_f', '_r'))
        pares = pares[pares['id_producto_f'] != pares['id_producto_r']]
        if pares.empty:
            return pd.DataFrame()
        conteo = pares.groupby(['id_producto_f', 'id_producto_r']).size().reset_index(name='frec')
        return conteo.sort_values(['id_producto_f', 'frec'], ascending=[True, False])

    # ----------------------------------------------------------
    # RECOMENDACIÓN POR TAGS (fallback)
    # ----------------------------------------------------------
    def _recomendar_por_tags(self, id_fuente, tags_fuente):
        if not tags_fuente:
            return None
        tags_list = [t.strip().lower() for t in str(tags_fuente).split(',')]

        def score_tags(row):
            if row['id'] == id_fuente:
                return 0
            tags_dest = [t.strip().lower() for t in str(row['tags']).split(',')]
            return len(set(tags_list) & set(tags_dest))

        self.df_productos['tmp_score'] = self.df_productos.apply(score_tags, axis=1)
        top = self.df_productos.sort_values('tmp_score', ascending=False).iloc[0]
        result_id = int(top['id']) if top['tmp_score'] > 0 else None
        # Limpiar columna temporal
        self.df_productos.drop(columns=['tmp_score'], inplace=True, errors='ignore')
        return result_id

    # ----------------------------------------------------------
    # BÚSQUEDA DE PRODUCTO (Exacto → Parcial → Fuzzy)
    # ----------------------------------------------------------
    def _buscar_producto(self, query: str):
        """Busca un producto por ID, texto parcial o fuzzy match."""
        query = query.lower().strip()
        match = pd.DataFrame()

        if query.isdigit():
            match = self.df_productos[self.df_productos['id'] == int(query)]
        if match.empty:
            match = self.df_productos[self.df_productos['search_text'].str.contains(query, na=False)]
        if match.empty:
            cercanos = get_close_matches(query, self.df_productos['nombre_low'].tolist(), n=1, cutoff=0.5)
            if cercanos:
                match = self.df_productos[self.df_productos['nombre_low'] == cercanos[0]]

        return match

    # ----------------------------------------------------------
    # ENDPOINT 1: RECOMENDACIÓN HÍBRIDA
    # ----------------------------------------------------------
    def obtener_recomendacion(self, user_id: str, busqueda: str) -> dict:
        """
        Devuelve el producto recomendado completo + metadatos.
        Lógica: personal (>=3 pedidos) → global → tags → None
        """
        match = self._buscar_producto(busqueda)
        if match.empty:
            return {
                "busqueda": busqueda,
                "producto_encontrado": None,
                "recomendacion": None,
                "metodo": "ninguno"
            }

        prod_f = match.iloc[0]
        id_f = int(prod_f['id'])
        tags_f = prod_f['tags']
        nombre_encontrado = prod_f['nombre_f']

        # Determinar método de recomendación
        metodo = "global"
        rec = pd.DataFrame()

        num_pedidos = len(self.df_pedidos[self.df_pedidos['id_usuario'] == user_id])

        if num_pedidos >= 3:
            detalles_u = self.df_detalles[self.df_detalles['id_usuario'] == user_id]
            matriz_p = self._generar_matriz_segura(detalles_u)
            if not matriz_p.empty and 'id_producto_f' in matriz_p.columns:
                rec = matriz_p[matriz_p['id_producto_f'] == id_f]
                if not rec.empty:
                    metodo = "personal"

            if rec.empty:
                rec = self.matriz_global[self.matriz_global['id_producto_f'] == id_f]
                metodo = "global"
        else:
            rec = self.matriz_global[self.matriz_global['id_producto_f'] == id_f]

        # Obtener ID recomendado
        id_recomendado = None
        if not rec.empty:
            id_recomendado = int(rec.iloc[0]['id_producto_r'])
        else:
            id_recomendado = self._recomendar_por_tags(id_f, tags_f)
            if id_recomendado:
                metodo = "tags"
            else:
                metodo = "ninguno"

        # Construir respuesta con datos completos del producto
        recomendacion = None
        if id_recomendado is not None:
            prod_rec = self.df_productos[self.df_productos['id'] == id_recomendado]
            if not prod_rec.empty:
                p = prod_rec.iloc[0]
                razones = {
                    "personal": "Basado en tu historial de compras",
                    "global": "Los clientes que compraron esto también compraron",
                    "tags": "Producto similar por categoría"
                }
                recomendacion = {
                    "id": int(p['id']),
                    "nombre": p.get('nombre') or p.get('nombre_f'),
                    "descripcion": p.get('descripcion'),
                    "precio": p.get('precio'),
                    "imagen_url": p.get('imagen_url'),
                    "tags": p.get('tags'),
                    "razon": razones.get(metodo, "Recomendación general")
                }

        if recomendacion:
            recomendacion = self._limpiar_nan([recomendacion])[0]

        return {
            "busqueda": busqueda,
            "producto_encontrado": nombre_encontrado,
            "recomendacion": recomendacion,
            "metodo": metodo
        }

    # ----------------------------------------------------------
    # ENDPOINT 2: TENDENCIAS (Top N más vendidos)
    
    # ----------------------------------------------------------
    def obtener_tendencias(self, limit: int = 10) -> dict:
        """Top N productos más vendidos basado en detalle_pedido."""
        if self.df_detalles.empty:
            return {"total": 0, "productos": []}

        conteo = (
            self.df_detalles
            .groupby('id_producto')
            .size()
            .reset_index(name='cantidad_vendida')
            .sort_values('cantidad_vendida', ascending=False)
            .head(limit)
        )

        productos = []
        for i, row in enumerate(conteo.itertuples(), 1):
            prod = self.df_productos[self.df_productos['id'] == int(row.id_producto)]
            if not prod.empty:
                p = prod.iloc[0]
                productos.append({
                    "id": int(p['id']),
                    "nombre": p.get('nombre') or p.get('nombre_f'),
                    "descripcion": p.get('descripcion'),
                    "precio": p.get('precio'),
                    "imagen_url": p.get('imagen_url'),
                    "cantidad_vendida": int(row.cantidad_vendida),
                    "posicion": i
                })

        return {"total": len(productos), "productos": self._limpiar_nan(productos)}

    # ----------------------------------------------------------
    # ENDPOINT 3: BAJA ROTACIÓN
    # ----------------------------------------------------------
    def obtener_baja_rotacion(self, limit: int = 10) -> dict:
        """Productos con menor presencia en pedidos (incluye 0 ventas)."""
        if self.df_productos.empty:
            return {"total": 0, "productos": []}

        # Contar ventas por producto
        if not self.df_detalles.empty:
            conteo = (
                self.df_detalles
                .groupby('id_producto')
                .size()
                .reset_index(name='veces_vendido')
            )
            merged = self.df_productos.merge(
                conteo, left_on='id', right_on='id_producto', how='left'
            )
            merged['veces_vendido'] = merged['veces_vendido'].fillna(0).astype(int)
        else:
            merged = self.df_productos.copy()
            merged['veces_vendido'] = 0

        # Ordenar de menor a mayor ventas
        bottom = merged.sort_values('veces_vendido', ascending=True).head(limit)

        productos = []
        for row in bottom.itertuples():
            productos.append({
                "id": int(row.id),
                "nombre": getattr(row, 'nombre', None) or getattr(row, 'nombre_f', None),
                "descripcion": getattr(row, 'descripcion', None),
                "precio": getattr(row, 'precio', None),
                "stock": getattr(row, 'stock', None),
                "imagen_url": getattr(row, 'imagen_url', None),
                "veces_vendido": int(row.veces_vendido)
            })
        
       

        return {"total": len(productos), "productos": self._limpiar_nan(productos)}


# ============================================================
# FUNCIONES PÚBLICAS (las que llaman las routes)
# ============================================================

def _get_motor() -> NearBuyRecommender:
    """Singleton con recarga automática cada RELOAD_INTERVAL segundos."""
    global _motor_instance, _last_reload
    now = time.time()
    if _motor_instance is None or (now - _last_reload) > RELOAD_INTERVAL:
        _motor_instance = NearBuyRecommender()
        _last_reload = now
    return _motor_instance


async def get_recomendacion(user_id: str, busqueda: str) -> dict:
    try:
        motor = _get_motor()
        return motor.obtener_recomendacion(user_id, busqueda)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en recomendación IA: {e}")


async def get_tendencias(limit: int = 10) -> dict:
    try:
        motor = _get_motor()
        return motor.obtener_tendencias(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en tendencias IA: {e}")


async def get_baja_rotacion(limit: int = 10) -> dict:
    try:
        motor = _get_motor()
        return motor.obtener_baja_rotacion(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en baja rotación IA: {e}")


async def recargar_datos() -> dict:
    """Fuerza recarga de datos (útil después de muchas ventas)."""
    try:
        global _motor_instance, _last_reload
        _motor_instance = NearBuyRecommender()
        _last_reload = time.time()
        return {"status": "ok", "message": "Datos de IA recargados correctamente"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al recargar IA: {e}")