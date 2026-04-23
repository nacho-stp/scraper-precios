import requests

def buscar_precios_farmacity(busqueda):
    print(f"Buscando '{busqueda}' en Farmacity...\n")
    
    url = f"https://www.farmacity.com/api/catalog_system/pub/products/search/?ft={busqueda}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        respuesta = requests.get(url, headers=headers)
        
        # ¡ACÁ ESTÁ LA MAGIA! Ahora aceptamos 200 (OK) y 206 (Partial Content)
        if respuesta.status_code in [200, 206]:
            productos = respuesta.json()
            
            for prod in productos[:5]:
                nombre = prod.get('productName')
                link = prod.get('link')
                
                try:
                    precio = prod['items'][0]['sellers'][0]['commertialOffer']['Price']
                    print(f"🧴 Producto: {nombre}")
                    print(f"💰 Precio: ${precio}")
                    print(f"🔗 Link: {link}")
                    print("-" * 40)
                except KeyError:
                    print(f"No se pudo encontrar el precio para: {nombre}")
        else:
            print(f"Error al conectar: {respuesta.status_code}")
            # Si te tira otro error, imprimimos la respuesta para ver qué pasa
            print(respuesta.text) 
            
    except Exception as e:
        print(f"Hubo un error fatal: {e}")

buscar_precios_farmacity("cerave")