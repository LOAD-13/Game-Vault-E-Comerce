"""
Script para descargar covers de juegos desde RAWG API
Ejecutar: python scripts/descargar_covers_rawg.py
"""

import requests
import os
import json
import time
from pathlib import Path
from decouple import config

# Configuración
RAWG_API_KEY = config('RAWG_API_KEY')
BASE_URL = 'https://api.rawg.io/api'
COVERS_DIR = Path('media/juegos/covers')
OUTPUT_JSON = Path('scripts/juegos_data.json')

# Crear directorio si no existe
COVERS_DIR.mkdir(parents=True, exist_ok=True)

def descargar_imagen(url, filename):
    """Descarga una imagen y la guarda localmente"""
    try:
        response = requests.get(url, stream=True, timeout=10)
        if response.status_code == 200:
            filepath = COVERS_DIR / filename
            with open(filepath, 'wb') as file:
                for chunk in response.iter_content(chunk_size=8192):
                    file.write(chunk)
            print(f"  ✓ Cover descargado: {filename}")
            return str(filename)
        else:
            print(f"  ✗ Error al descargar cover: {response.status_code}")
            return None
    except Exception as e:
        print(f"  ✗ Error al descargar imagen: {str(e)}")
        return None


def obtener_juegos_populares(cantidad=50):
    """Obtiene juegos populares de RAWG API"""
    print(f"\n🎮 Descargando {cantidad} juegos populares de RAWG API...\n")
    
    juegos_data = []
    page = 1
    page_size = 20
    total_descargados = 0
    
    while total_descargados < cantidad:
        print(f"📄 Página {page}...")
        
        # Endpoint de juegos ordenados por rating
        url = f"{BASE_URL}/games"
        params = {
            'key': RAWG_API_KEY,
            'page': page,
            'page_size': page_size,
            'ordering': '-rating',
            'metacritic': '75,100',  # Solo juegos bien valorados
        }
        
        try:
            response = requests.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                juegos = data.get('results', [])
                
                if not juegos:
                    print("No hay más juegos disponibles.")
                    break
                
                for juego in juegos:
                    if total_descargados >= cantidad:
                        break
                    
                    # Extraer información básica
                    nombre = juego.get('name', 'Unknown')
                    slug = juego.get('slug', '')
                    background_image = juego.get('background_image', '')
                    
                    if not background_image:
                        print(f"  ⊘ {nombre}: Sin cover disponible")
                        continue
                    
                    print(f"\n{total_descargados + 1}. {nombre}")
                    
                    # Descargar cover
                    extension = background_image.split('.')[-1].split('?')[0]
                    if extension not in ['jpg', 'jpeg', 'png', 'webp']:
                        extension = 'jpg'
                    
                    filename = f"{slug}.{extension}"
                    cover_path = descargar_imagen(background_image, filename)
                    
                    if cover_path:
                        # Guardar datos del juego
                        juego_info = {
                            'nombre': nombre,
                            'slug': slug,
                            'cover': cover_path,
                            'descripcion': juego.get('description_raw', '')[:500] if juego.get('description_raw') else f"Descripción de {nombre}",
                            'descripcion_corta': juego.get('short_description', f"Descripción breve de {nombre}")[:300],
                            'rating': juego.get('rating', 4.0),
                            'metacritic': juego.get('metacritic', 80),
                            'released': juego.get('released', '2024-01-01'),
                            'genres': [g['name'] for g in juego.get('genres', [])],
                            'platforms': [p['platform']['name'] for p in juego.get('platforms', [])],
                            'esrb_rating': juego.get('esrb_rating', {}).get('name', 'Everyone') if juego.get('esrb_rating') else 'Everyone',
                        }
                        
                        juegos_data.append(juego_info)
                        total_descargados += 1
                    
                    # Respetar rate limit (5 requests por segundo)
                    time.sleep(0.5)
                
                page += 1
                time.sleep(1)  # Pausa entre páginas
                
            elif response.status_code == 429:
                print("⏳ Rate limit alcanzado. Esperando 60 segundos...")
                time.sleep(60)
            else:
                print(f"✗ Error en la API: {response.status_code}")
                break
                
        except Exception as e:
            print(f"✗ Error al obtener juegos: {str(e)}")
            break
    
    return juegos_data


def guardar_json(juegos_data):
    """Guarda los datos de juegos en un archivo JSON"""
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(juegos_data, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Datos guardados en {OUTPUT_JSON}")


def main():
    print("=" * 60)
    print("   DESCARGA DE COVERS DESDE RAWG API")
    print("=" * 60)
    
    if not RAWG_API_KEY:
        print("\n✗ ERROR: No se encontró RAWG_API_KEY en el archivo .env")
        print("  Obtén tu API Key en: https://rawg.io/apidocs")
        return
    
    # Descargar juegos
    juegos_data = obtener_juegos_populares(cantidad=50)
    
    if juegos_data:
        # Guardar JSON
        guardar_json(juegos_data)
        
        print("\n" + "=" * 60)
        print(f"✓ COMPLETADO: {len(juegos_data)} juegos descargados")
        print("=" * 60)
        print("\nPróximo paso:")
        print("  python manage.py poblar_juegos")
    else:
        print("\n✗ No se descargaron juegos.")


if __name__ == '__main__':
    main()
