import requests
from supabase import create_client, Client

# --- 1. CONFIGURACIÓN DE LA BASE DE DATOS ---
SUPABASE_URL = "https://niavzcyljvhkyrlxhdsd.supabase.co" # Reemplazar
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5pYXZ6Y3lsanZoa3lybHhoZHNkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzY5NDk2ODgsImV4cCI6MjA5MjUyNTY4OH0.BCwb2isTQAaAeLCvqo5-Nb7TyruEGUcF4Fq8XNKuhJc"   # Reemplazar

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# --- 2. FUNCIÓN PRINCIPAL ---
def buscar_y_guardar_pigmento(busqueda):
    print(f"Buscando '{busqueda}' en Pigmento...\n")
    url = f"https://www.perfumeriaspigmento.com.ar/api/catalog_system/pub/products/search/?ft={busqueda}"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        respuesta = requests.get(url, headers=headers)
        
        if respuesta.status_code in [200, 206]:
            productos = respuesta.json()
            if len(productos) == 0:
                print("No se encontró ningún producto.")
                return
            
            # Agarramos el primer producto de la lista para hacer la prueba
            prod = productos[0]
            nombre = prod.get('productName')
            link = prod.get('link')
            marca = prod.get('brand', 'Desconocida')
            
            # Entramos a la estructura del JSON para sacar código de barras y precio
            item = prod['items'][0]
            # Si la API no nos da el EAN (código de barras), usamos el nombre como plan B para que no falle
            ean = item.get('ean', nombre) 
            precio = item['sellers'][0]['commertialOffer']['Price']
            
            print(f"🧴 Producto: {nombre}")
            print(f"💰 Precio: ${precio}")
            print("⏳ Guardando en Supabase...")
            
            # --- MAGIA DE BASE DE DATOS ---
            
            # Paso A: Guardamos el Producto (Upsert)
            datos_producto = {
                "ean": ean,
                "nombre": nombre,
                "marca": marca,
                "imagen_url": link
            }
            # Lo mandamos a la tabla y le pedimos que nos devuelva lo que insertó (.execute())
            prod_db = supabase.table("productos").upsert(datos_producto).execute()
            
            # Capturamos el ID autogenerado del producto
            producto_id = prod_db.data[0]['id']
            
            # Paso B: Guardamos el Precio
            # Sabemos que farmacia_id = 2 es Pigmento
            datos_precio = {
                "producto_id": producto_id,
                "farmacia_id": 2, 
                "precio": precio,
                "url_compra": link
            }
            supabase.table("precios").insert(datos_precio).execute()
            
            print("✅ ¡Éxito total! Producto y precio guardados en la nube.")
            print("-" * 40)
            
        else:
            print(f"Error al conectar con la API: {respuesta.status_code}")
            
    except Exception as e:
        print(f"Hubo un error fatal: {e}")

# Ejecutamos la función
buscar_y_guardar_pigmento("dermaglos")