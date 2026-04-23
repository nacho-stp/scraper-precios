import os
import requests
from bs4 import BeautifulSoup
from supabase import create_client, Client

# --- 1. CONFIGURACIÓN ---
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- 2. PRODUCTOS ---
PRODUCTOS_A_BUSCAR = [
    "cerave crema hidratante",
    "eucerin protector solar"
]

# --- 3. FARMACIAS (Ahora le agregamos un 'tipo' para saber cómo leerlas) ---
FARMACIAS = [
    {
        "id": 1, "nombre": "Farmacity", "tipo": "api", 
        "url_base": "https://www.farmacity.com/api/catalog_system/pub/products/search/?ft="
    },
    {
        "id": 2, "nombre": "Pigmento", "tipo": "api", 
        "url_base": "https://www.perfumeriaspigmento.com.ar/api/catalog_system/pub/products/search/?ft="
    },
    {
        "id": 3, "nombre": "Central Oeste", "tipo": "html", 
        "url_base": "https://www.centraloeste.com.ar/catalogsearch/result/?q="
    }
]

headers = {"User-Agent": "Mozilla/5.0"}

# --- 4. FUNCIÓN PARA LIMPIAR PRECIOS COMO "$ 23.160,00" -> 23160.00 ---
def limpiar_precio(precio_texto):
    try:
        # Le sacamos el $, los espacios, los puntos de miles y cambiamos la coma decimal por punto
        precio_limpio = precio_texto.replace('$', '').replace(' ', '').replace('.', '').replace(',', '.')
        return float(precio_limpio)
    except:
        return 0.0

# --- 5. EL MOTOR MULTI-SISTEMA ---
def ejecutar_super_scraper():
    print("🚀 Iniciando el Super Scraper v2.0...\n")
    
    for busqueda in PRODUCTOS_A_BUSCAR:
        print(f"--- 🧴 Buscando: {busqueda.upper()} ---")
        
        for farmacia in FARMACIAS:
            print(f"🔎 Consultando en {farmacia['nombre']}...")
            url = f"{farmacia['url_base']}{busqueda}"
            
            try:
                respuesta = requests.get(url, headers=headers)
                
                if respuesta.status_code not in [200, 206]:
                    print(f"⚠️ Error de conexión en {farmacia['nombre']}")
                    continue
                
                # VARIABLES PARA GUARDAR EN BASE DE DATOS
                nombre, link, ean, precio = "", "", "", 0.0
                
                # ==========================================
                # LÓGICA 1: FARMACIAS CON API (Farmacity, Pigmento)
                # ==========================================
                if farmacia['tipo'] == 'api':
                    productos = respuesta.json()
                    if len(productos) == 0:
                        print(f"❌ No se encontró en {farmacia['nombre']}")
                        continue
                        
                    prod = productos[0]
                    nombre = prod.get('productName')
                    link = prod.get('link')
                    item = prod['items'][0]
                    ean = item.get('ean', nombre)
                    
                    try:
                        precio = float(item['sellers'][0]['commertialOffer']['Price'])
                    except KeyError:
                        precio = 0.0

                # ==========================================
                # LÓGICA 2: FARMACIAS CON HTML (Central Oeste)
                # ==========================================
                elif farmacia['tipo'] == 'html':
                    soup = BeautifulSoup(respuesta.text, 'html.parser')
                    productos = soup.find_all('div', class_='product-item-info')
                    
                    if len(productos) == 0:
                        print(f"❌ No se encontró en {farmacia['nombre']}")
                        continue
                        
                    # Agarramos la primera tarjeta
                    prod = productos[0]
                    
                    etiqueta_nombre = prod.find('a', class_='product-item-link')
                    nombre = etiqueta_nombre.text.strip() if etiqueta_nombre else "Desconocido"
                    link = etiqueta_nombre['href'] if etiqueta_nombre and 'href' in etiqueta_nombre.attrs else ""
                    
                    # Como no hay código de barras visible, usamos el nombre como EAN
                    ean = nombre 
                    
                    etiqueta_precio = prod.find('span', class_='price')
                    precio_texto = etiqueta_precio.text.strip() if etiqueta_precio else "0"
                    precio = limpiar_precio(precio_texto)

                # ==========================================
                # GUARDADO EN SUPABASE (Común para todas)
                # ==========================================
                if precio <= 0:
                    print(f"⚠️ Sin stock o error de precio en {farmacia['nombre']}")
                    continue

                print(f"✅ Encontrado: {nombre[:30]}... | ${precio}")
                
                datos_producto = {
                    "ean": ean, "nombre": nombre, "marca": "Desconocida", "imagen_url": link
                }
                prod_db = supabase.table("productos").upsert(datos_producto).execute()
                producto_id = prod_db.data[0]['id']
                
                datos_precio = {
                    "producto_id": producto_id, "farmacia_id": farmacia["id"], 
                    "precio": precio, "url_compra": link
                }
                supabase.table("precios").insert(datos_precio).execute()
                    
            except Exception as e:
                print(f"❌ Error fatal con {farmacia['nombre']}: {e}")
        
        print("-" * 40)
        
    print("🎉 ¡Proceso terminado! Base de datos actualizada con 3 farmacias.")

ejecutar_super_scraper()