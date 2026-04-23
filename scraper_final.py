import os
import requests
from bs4 import BeautifulSoup
from supabase import create_client, Client

# --- 1. CONFIGURACIÓN DE SEGURIDAD ---
# GitHub Actions leerá esto desde los 'Secrets' que configuraste
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- 2. LISTA DE PRODUCTOS (Podés agregar más acá) ---
PRODUCTOS_A_BUSCAR = [
    "cerave crema hidratante",
    "eucerin protector solar",
    "neutrogena hydro boost",
    "dermaglos facial"
]

# --- 3. DICCIONARIO DE FARMACIAS ---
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
    },
    {
        "id": 4, "nombre": "Paradineiro", "tipo": "html", 
        "url_base": "https://www.paradineirofarmacias.com.ar/shop?search=" 
    }
]

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# --- 4. FUNCIÓN PARA LIMPIAR PRECIOS (Filtrado de centavos y dobles precios) ---
def limpiar_precio(precio_texto):
    try:
        # Si vienen dos precios (viejo y nuevo), nos quedamos con el último después del '$'
        if '$' in precio_texto:
            precio_texto = precio_texto.split('$')[-1].strip()
        
        # Unificamos: sacamos puntos de miles y cambiamos coma por espacio para procesar
        precio_texto = precio_texto.replace('.', '').replace(',', ' ')
        
        # Si hay un espacio (típico de centavos separados), lo cambiamos por un punto decimal real
        precio_texto = precio_texto.replace(' ', '.')
        
        return float(precio_texto)
    except:
        return 0.0

# --- 5. MOTOR DE EXTRACCIÓN ---
def ejecutar_super_scraper():
    print("🚀 Iniciando Super Scraper Multi-Tienda...\n")
    
    for busqueda in PRODUCTOS_A_BUSCAR:
        print(f"--- 🧴 Buscando: {busqueda.upper()} ---")
        
        for farmacia in FARMACIAS:
            print(f"🔎 Consultando en {farmacia['nombre']}...")
            url = f"{farmacia['url_base']}{busqueda}"
            
            try:
                respuesta = requests.get(url, headers=headers, timeout=15)
                if respuesta.status_code not in [200, 206]:
                    continue
                
                nombre, link, ean, precio = "", "", "", 0.0
                
                # --- CASO API (Farmacity / Pigmento) ---
                if farmacia['tipo'] == 'api':
                    productos = respuesta.json()
                    if not productos: continue
                    
                    prod = productos[0]
                    nombre = prod.get('productName', '')
                    link = prod.get('link', '')
                    item = prod['items'][0]
                    ean = item.get('ean', nombre)
                    try:
                        precio = float(item['sellers'][0]['commertialOffer']['Price'])
                    except: precio = 0.0

                # --- CASO HTML (Central Oeste / Paradineiro) ---
                elif farmacia['tipo'] == 'html':
                    soup = BeautifulSoup(respuesta.text, 'html.parser')
                    
                    if farmacia['nombre'] == 'Central Oeste':
                        tarjetas = soup.find_all('div', class_='product-item-info')
                    else: # Paradineiro
                        tarjetas = soup.find_all('div', class_='product-list-item')
                    
                    if not tarjetas: continue
                    
                    target = tarjetas[0] # Agarramos el primer resultado
                    
                    if farmacia['nombre'] == 'Central Oeste':
                        tag_n = target.find('a', class_='product-item-link')
                        nombre = tag_n.text.strip() if tag_n else "Desconocido"
                        link = tag_n['href'] if tag_n and 'href' in tag_n.attrs else ""
                        tag_p = target.find('span', class_='price')
                        precio_raw = tag_p.text.strip() if tag_p else "0"
                    else: # Paradineiro
                        tag_n = target.find(['h2', 'h3', 'a', 'h4'], class_=lambda c: c and ('title' in c.lower() or 'name' in c.lower()))
                        nombre = tag_n.text.strip() if tag_n else "Desconocido"
                        link = tag_n['href'] if tag_n and 'href' in tag_n.attrs else ""
                        if link.startswith('/'): link = "https://www.paradineirofarmacias.com.ar" + link
                        tag_p = target.find(class_=lambda c: c and 'price' in c.lower())
                        precio_raw = tag_p.text.strip() if tag_p else "0"

                    ean = nombre
                    precio = limpiar_precio(precio_raw)

                # --- GUARDADO EN BASE DE DATOS ---
                if precio > 0:
                    print(f"✅ Encontrado: {nombre[:35]}... | ${precio}")
                    
                    # 1. Insertar/Actualizar Producto
                    res_prod = supabase.table("productos").upsert({
                        "ean": ean, "nombre": nombre, "marca": "Varios", "imagen_url": link
                    }).execute()
                    
                    # 2. Insertar historial de precio
                    if res_prod.data:
                        producto_id = res_prod.data[0]['id']
                        supabase.table("precios").insert({
                            "producto_id": producto_id, 
                            "farmacia_id": farmacia["id"], 
                            "precio": precio, 
                            "url_compra": link
                        }).execute()
                else:
                    print(f"⚠️ Sin stock en {farmacia['nombre']}")
                    
            except Exception as e:
                print(f"❌ Error en {farmacia['nombre']}: {e}")
        
        print("-" * 50)

if __name__ == "__main__":
    ejecutar_super_scraper()