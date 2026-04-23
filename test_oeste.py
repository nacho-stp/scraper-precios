import requests
from bs4 import BeautifulSoup

def probar_central_oeste(busqueda):
    print(f"Buscando '{busqueda}' en Central Oeste...\n")
    
    # La URL de búsqueda de Central Oeste
    url = f"https://www.centraloeste.com.ar/catalogsearch/result/?q={busqueda}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        respuesta = requests.get(url, headers=headers)
        
        if respuesta.status_code == 200:
            # Magia pura: le pasamos el HTML crudo a BeautifulSoup
            soup = BeautifulSoup(respuesta.text, 'html.parser')
            
            # Buscamos todos los <div> que tengan la clase que descubriste en tu foto
            productos = soup.find_all('div', class_='product-item-info')
            
            if len(productos) == 0:
                print("No se encontró ningún producto. Capaz cambiaron la página.")
                return
                
            print(f"¡Exito! Encontramos {len(productos)} tarjetas en el HTML. Leemos las primeras 3:\n")
            
            for prod in productos[:3]:
                # Buscamos el nombre (suele estar en una etiqueta <a> con clase product-item-link)
                etiqueta_nombre = prod.find('a', class_='product-item-link')
                nombre = etiqueta_nombre.text.strip() if etiqueta_nombre else "No encontré el nombre"
                
                # Buscamos el precio (suele estar en un <span> con clase price)
                etiqueta_precio = prod.find('span', class_='price')
                precio = etiqueta_precio.text.strip() if etiqueta_precio else "No encontré el precio"
                
                print(f"🧴 Producto: {nombre}")
                print(f"💰 Precio: {precio}")
                print("-" * 40)
                
        else:
            print(f"Fallo de conexión: {respuesta.status_code}")
            
    except Exception as e:
        print(f"Error en el código: {e}")

# Ejecutamos
probar_central_oeste("dermaglos")