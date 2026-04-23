import requests

def buscar_precios_pigmento(busqueda):
    print(f"Buscando '{busqueda}' en Pigmento...\n")
    
    # URL de la API de Pigmento
    url = f"https://www.perfumeriaspigmento.com.ar/api/catalog_system/pub/products/search/?ft={busqueda}"
    
    # Nos disfrazamos de navegador
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        respuesta = requests.get(url, headers=headers)
        
        # Aceptamos 200 (OK) y 206 (Partial Content)
        if respuesta.status_code in [200, 206]:
            productos = respuesta.json()
            
            # --- LA VALIDACIÓN NUEVA ---
            # Si el JSON viene vacío (longitud 0), avisamos y cortamos acá
            if len(productos) == 0:
                print(f"No se encontró ningún producto con la palabra '{busqueda}'.")
                return 
            # ---------------------------
            
            # Si pasó la validación, recorremos los primeros 5
            for prod in productos[:5]:
                nombre = prod.get('productName')
                link = prod.get('link')
                
                try:
                    # Buscamos el precio en la ruta falopa del JSON
                    precio = prod['items'][0]['sellers'][0]['commertialOffer']['Price']
                    print(f"🧴 Producto: {nombre}")
                    print(f"💰 Precio: ${precio}")
                    print(f"🔗 Link: {link}")
                    print("-" * 40)
                except KeyError:
                    print(f"No se pudo encontrar el precio para: {nombre}")
        else:
            print(f"Error al conectar: {respuesta.status_code}")
            print(respuesta.text) 
            
    except Exception as e:
        print(f"Hubo un error fatal: {e}")

# Ejecutamos la función con una marca que sí venden
buscar_precios_pigmento("dermaglos")