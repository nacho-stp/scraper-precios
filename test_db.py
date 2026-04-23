from supabase import create_client, Client

# Pegá acá tu URL y tu Key
SUPABASE_URL = "https://niavzcyljvhkyrlxhdsd.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5pYXZ6Y3lsanZoa3lybHhoZHNkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzY5NDk2ODgsImV4cCI6MjA5MjUyNTY4OH0.BCwb2isTQAaAeLCvqo5-Nb7TyruEGUcF4Fq8XNKuhJc"

# Iniciamos la conexión mágica
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

try:
    print("Conectando a Supabase...\n")
    
    # Le decimos a Supabase: "Che, de la tabla 'farmacias', traeme todo (*)"
    respuesta = supabase.table("farmacias").select("*").execute()
    
    # Imprimimos lo que nos devolvió
    print("¡Conexión exitosa! Estas son tus farmacias:")
    for farmacia in respuesta.data:
        print(f"- {farmacia['nombre']} (ID: {farmacia['id']})")

except Exception as e:
    print(f"Uy, algo falló con la base de datos: {e}") 
    from supabase import create_client, Client

# Pegá acá tu URL y tu Key
SUPABASE_URL = "https://tu-proyecto.supabase.co"
SUPABASE_KEY = "tu-chorizo-de-letras-largo-anon-key"

# Iniciamos la conexión mágica
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

try:
    print("Conectando a Supabase...\n")
    
    # Le decimos a Supabase: "Che, de la tabla 'farmacias', traeme todo (*)"
    respuesta = supabase.table("farmacias").select("*").execute()
    
    # Imprimimos lo que nos devolvió
    print("¡Conexión exitosa! Estas son tus farmacias:")
    for farmacia in respuesta.data:
        print(f"- {farmacia['nombre']} (ID: {farmacia['id']})")

except Exception as e:
    print(f"Uy, algo falló con la base de datos: {e}")