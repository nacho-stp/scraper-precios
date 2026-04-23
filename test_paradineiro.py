import requests
from bs4 import BeautifulSoup

def probar_paradineiro(busqueda):
    print(f"Buscando '{busqueda}' en Paradineiro...\n")
    
    # IMPORTANTE: Reemplazá esto si la URL en tu navegador es distinta
    url = f"https://www.paradineirofarmacias.com.ar/shop?search=={busqueda}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        respuesta = requests.get(url, headers=headers)
        
        if respuesta.status_code == 200:
            soup = BeautifulSoup(respuesta.text, 'html.parser')
            
            # Buscamos el contenedor exacto que descubriste en la captura
            productos = soup.find_all('div', class_='product-list-item')
            
            if len(productos) == 0:
                print("No se encontró ninguna tarjeta. Capaz la URL base es distinta.")
                return
                
            print(f"¡Éxito! Encontramos {len(productos)} tarjetas. Leemos las primeras 3:\n")
            
            for prod in productos[:3]:
                # Buscamos de forma genérica el título (etiquetas a, h2 o h3)
                etiqueta_nombre = prod.find(['h2', 'h3', 'a', 'h4'], class_=lambda c: c and ('title' in c.lower() or 'name' in c.lower()))
                # Plan B si no tiene clase "title": agarramos el primer link que no esté vacío
                if not etiqueta_nombre:
                    enlaces = prod.find_all('a')
                    etiqueta_nombre = next((enlace for enlace in enlaces if enlace.text.strip()), None)

                nombre = etiqueta_nombre.text.strip() if etiqueta_nombre else "No encontré el nombre"
                
                # Buscamos de forma genérica el precio
                etiqueta_precio = prod.find(class_=lambda c: c and 'price' in c.lower())
                precio = etiqueta_precio.text.strip() if etiqueta_precio else "No encontré el precio"
                
                print(f"🧴 Producto: {nombre}")
                print(f"💰 Precio: {precio}")
                print("-" * 40)
                
        else:
            print(f"Fallo de conexión: {respuesta.status_code}")
            
    except Exception as e:
        print(f"Error en el código: {e}")

# Ejecutamos
probar_paradineiro("dermaglos")