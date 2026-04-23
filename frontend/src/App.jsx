import { useEffect, useState } from 'react'
import { createClient } from '@supabase/supabase-js'

// Meté acá tus credenciales (las mismas que usaste en el bot)
const supabase = createClient('https://niavzcyljvhkyrlxhdsd.supabase.co', 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im5pYXZ6Y3lsanZoa3lybHhoZHNkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzY5NDk2ODgsImV4cCI6MjA5MjUyNTY4OH0.BCwb2isTQAaAeLCvqo5-Nb7TyruEGUcF4Fq8XNKuhJc')

function App() {
  const [productos, setProductos] = useState([])

  useEffect(() => {
    getProducts()
  }, [])

  async function getProducts() {
    // Esta consulta trae los productos y su precio más bajo actual
    const { data } = await supabase
      .from('productos')
      .select(`
        id,
        nombre,
        precios (
          precio,
          farmacia_id,
          url_compra
        )
      `)
    
    setProductos(data)
  }

  return (
    <div style={{ padding: '20px', fontFamily: 'sans-serif' }}>
      <h1>🌸 FarmaCompara</h1>
      <div style={{ display: 'grid', gap: '20px' }}>
        {productos.map(p => (
          <div key={p.id} style={{ border: '1px solid #ddd', padding: '15px', borderRadius: '8px' }}>
            <h3>{p.nombre}</h3>
            {p.precios && p.precios.length > 0 ? (
              <p>Mejor precio: <strong>${Math.min(...p.precios.map(pr => pr.precio))}</strong></p>
            ) : (
              <p>Sin precios hoy</p>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}

export default App