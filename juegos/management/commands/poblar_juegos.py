from django.core.management.base import BaseCommand
from django.utils.text import slugify
from django.core.files import File
from juegos.models import Juego, Plataforma, Genero, Desarrolladora
from pedidos.models import CodigoActivacion
import json
from pathlib import Path
from decimal import Decimal
import random
from datetime import datetime


class Command(BaseCommand):
    help = 'Pobla la base de datos con juegos desde el archivo JSON de RAWG'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Elimina todos los juegos existentes antes de poblar',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.HTTP_INFO("=" * 60))
        self.stdout.write(self.style.HTTP_INFO("   POBLACIÓN DE BASE DE DATOS - GAMEVAULT"))
        self.stdout.write(self.style.HTTP_INFO("=" * 60))

        # Limpiar datos si se especifica
        if options['clear']:
            self.stdout.write(self.style.WARNING("\n⚠ Limpiando base de datos..."))
            Juego.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("✓ Juegos eliminados\n"))

        # 1. Crear plataformas
        self.crear_plataformas()

        # 2. Crear géneros
        self.crear_generos()

        # 3. Crear desarrolladoras
        self.crear_desarrolladoras()

        # 4. Poblar juegos desde JSON
        self.poblar_juegos_desde_json()

        # 5. Generar códigos de activación
        self.generar_codigos_activacion()

        self.stdout.write(self.style.HTTP_INFO("\n" + "=" * 60))
        self.stdout.write(self.style.SUCCESS("✓ POBLACIÓN COMPLETADA EXITOSAMENTE"))
        self.stdout.write(self.style.HTTP_INFO("=" * 60))
        self.stdout.write("\nAccede al admin para verificar los datos:")
        self.stdout.write("  http://127.0.0.1:8000/admin\n")

    def crear_plataformas(self):
        """Crea las plataformas de videojuegos"""
        self.stdout.write(self.style.HTTP_INFO("\n📱 Creando plataformas..."))

        plataformas_data = [
            {'nombre': 'PC', 'icono': 'fa-desktop'},
            {'nombre': 'PlayStation 5', 'icono': 'fa-playstation'},
            {'nombre': 'PlayStation 4', 'icono': 'fa-playstation'},
            {'nombre': 'Xbox Series X/S', 'icono': 'fa-xbox'},
            {'nombre': 'Xbox One', 'icono': 'fa-xbox'},
            {'nombre': 'Nintendo Switch', 'icono': 'fa-gamepad'},
            {'nombre': 'iOS', 'icono': 'fa-apple'},
            {'nombre': 'Android', 'icono': 'fa-android'},
            {'nombre': 'Linux', 'icono': 'fa-linux'},
            {'nombre': 'macOS', 'icono': 'fa-apple'},
        ]

        for data in plataformas_data:
            plataforma, created = Plataforma.objects.get_or_create(
                nombre=data['nombre'],
                defaults={'icono': data['icono']}
            )
            if created:
                self.stdout.write(f"  ✓ {plataforma.nombre}")

        self.stdout.write(self.style.SUCCESS(f"\n✓ {Plataforma.objects.count()} plataformas creadas"))

    def crear_generos(self):
        """Crea los géneros de videojuegos"""
        self.stdout.write(self.style.HTTP_INFO("\n🎭 Creando géneros..."))

        generos_data = [
            ('Acción', 'Juegos de acción trepidantes y dinámicos'),
            ('Aventura', 'Explora mundos increíbles y vive grandes historias'),
            ('RPG', 'Juegos de rol con profundidad narrativa'),
            ('Shooter', 'Juegos de disparos en primera o tercera persona'),
            ('Estrategia', 'Planifica y conquista con tu mente'),
            ('Deportes', 'Simulaciones deportivas realistas'),
            ('Carreras', 'Velocidad y adrenalina en circuitos'),
            ('Puzzle', 'Desafía tu mente con rompecabezas'),
            ('Simulación', 'Experiencias realistas de simulación'),
            ('Plataformas', 'Salta y corre en mundos coloridos'),
            ('Horror', 'Terror y suspense en su máxima expresión'),
            ('Fighting', 'Combates uno contra uno épicos'),
            ('Indie', 'Creaciones independientes únicas'),
            ('MMORPG', 'Mundos online masivos'),
            ('Battle Royale', 'Último jugador en pie'),
        ]

        for nombre, descripcion in generos_data:
            genero, created = Genero.objects.get_or_create(
                nombre=nombre,
                defaults={'descripcion': descripcion}
            )
            if created:
                self.stdout.write(f"  ✓ {genero.nombre}")

        self.stdout.write(self.style.SUCCESS(f"\n✓ {Genero.objects.count()} géneros creados"))

    def crear_desarrolladoras(self):
        """Crea desarrolladoras populares"""
        self.stdout.write(self.style.HTTP_INFO("\n🏢 Creando desarrolladoras..."))

        desarrolladoras_data = [
            ('Rockstar Games', 'https://www.rockstargames.com', 'Creadores de GTA y Red Dead'),
            ('Valve', 'https://www.valvesoftware.com', 'Steam, Half-Life, Portal, Dota 2'),
            ('CD Projekt Red', 'https://www.cdprojektred.com', 'The Witcher, Cyberpunk 2077'),
            ('FromSoftware', 'https://www.fromsoftware.jp', 'Dark Souls, Elden Ring'),
            ('Bethesda', 'https://bethesda.net', 'Fallout, The Elder Scrolls'),
            ('Ubisoft', 'https://www.ubisoft.com', 'Assassins Creed, Far Cry'),
            ('Electronic Arts', 'https://www.ea.com', 'FIFA, Battlefield, The Sims'),
            ('Activision Blizzard', 'https://www.activisionblizzard.com', 'Call of Duty, World of Warcraft'),
            ('Nintendo', 'https://www.nintendo.com', 'Mario, Zelda, Pokémon'),
            ('Sony Interactive Entertainment', 'https://www.sie.com', 'God of War, The Last of Us'),
            ('Microsoft Studios', 'https://www.xbox.com', 'Halo, Forza, Gears of War'),
            ('Square Enix', 'https://www.square-enix.com', 'Final Fantasy, Kingdom Hearts'),
            ('Capcom', 'https://www.capcom.com', 'Resident Evil, Monster Hunter'),
            ('Bandai Namco', 'https://www.bandainamcoent.com', 'Dark Souls, Tekken, Dragon Ball'),
            ('Epic Games', 'https://www.epicgames.com', 'Fortnite, Unreal Engine'),
            ('Riot Games', 'https://www.riotgames.com', 'League of Legends, Valorant'),
            ('Mojang Studios', 'https://www.minecraft.net', 'Minecraft'),
            ('Supergiant Games', 'https://www.supergiantgames.com', 'Hades, Bastion'),
        ]

        for nombre, sitio_web, descripcion in desarrolladoras_data:
            dev, created = Desarrolladora.objects.get_or_create(
                nombre=nombre,
                defaults={
                    'sitio_web': sitio_web,
                    'descripcion': descripcion
                }
            )
            if created:
                self.stdout.write(f"  ✓ {dev.nombre}")

        self.stdout.write(self.style.SUCCESS(f"\n✓ {Desarrolladora.objects.count()} desarrolladoras creadas"))

    def poblar_juegos_desde_json(self):
        """Lee el JSON de RAWG y crea los juegos"""
        self.stdout.write(self.style.HTTP_INFO("\n🎮 Poblando juegos desde RAWG data..."))

        json_path = Path('scripts/juegos_data.json')

        if not json_path.exists():
            self.stdout.write(self.style.ERROR("\n✗ ERROR: No se encontró scripts/juegos_data.json"))
            self.stdout.write("  Ejecuta primero: python scripts/descargar_covers_rawg.py\n")
            return

        with open(json_path, 'r', encoding='utf-8') as f:
            juegos_data = json.load(f)

        # Mapeo de clasificaciones ESRB
        clasificacion_map = {
            'Everyone': 'E',
            'Everyone 10+': 'E10+',
            'Teen': 'T',
            'Mature': 'M',
            'Mature 17+': 'M',
            'Adults Only': 'AO',
            'Adults Only 18+': 'AO',
        }

        juegos_creados = 0

        for data in juegos_data:
            try:
                # Verificar si ya existe
                if Juego.objects.filter(slug=data['slug']).exists():
                    self.stdout.write(f"  ⊘ {data['nombre']} ya existe")
                    continue

                # Asignar desarrolladora aleatoria (o crear una genérica)
                desarrolladora = Desarrolladora.objects.order_by('?').first()
                if not desarrolladora:
                    desarrolladora = Desarrolladora.objects.create(
                        nombre='Independent Developer',
                        descripcion='Desarrolladora independiente'
                    )

                # Generar precio aleatorio
                precio_base = Decimal(random.choice([19.99, 29.99, 39.99, 49.99, 59.99]))
                tiene_descuento = random.random() < 0.3  # 30% de probabilidad de descuento
                precio_descuento = precio_base * Decimal(random.uniform(0.5, 0.9)) if tiene_descuento else None

                # Convertir fecha
                try:
                    fecha_lanzamiento = datetime.strptime(data['released'], '%Y-%m-%d').date()
                except:
                    fecha_lanzamiento = datetime(2024, 1, 1).date()

                # Crear juego
                juego = Juego.objects.create(
                    nombre=data['nombre'],
                    slug=data['slug'],
                    descripcion=data.get('descripcion', f"Descripción de {data['nombre']}"),
                    descripcion_corta=data.get('descripcion_corta', data['nombre'])[:300],
                    desarrolladora=desarrolladora,
                    cover=f"juegos/covers/{data['cover']}",
                    precio=precio_base,
                    precio_descuento=precio_descuento,
                    fecha_lanzamiento=fecha_lanzamiento,
                    clasificacion=clasificacion_map.get(data.get('esrb_rating', 'Everyone'), 'E'),
                    disponible=True,
                    destacado=random.random() < 0.2,  # 20% destacados
                )

                # Asignar plataformas
                for plataforma_nombre in data.get('platforms', []):
                    plataforma = Plataforma.objects.filter(nombre__icontains=plataforma_nombre.split()[0]).first()
                    if plataforma:
                        juego.plataformas.add(plataforma)

                # Asignar géneros
                for genero_nombre in data.get('genres', []):
                    genero = Genero.objects.filter(nombre__icontains=genero_nombre).first()
                    if genero:
                        juego.generos.add(genero)

                # Si no tiene plataformas/géneros, asignar por defecto
                if not juego.plataformas.exists():
                    juego.plataformas.add(Plataforma.objects.get(nombre='PC'))

                if not juego.generos.exists():
                    juego.generos.add(Genero.objects.get(nombre='Acción'))

                juegos_creados += 1
                self.stdout.write(f"  ✓ {juego.nombre} (${juego.precio})")

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"  ✗ Error con {data['nombre']}: {str(e)}"))

        self.stdout.write(self.style.SUCCESS(f"\n✓ {juegos_creados} juegos creados"))

    def generar_codigos_activacion(self):
        """Genera códigos de activación para cada juego"""
        self.stdout.write(self.style.HTTP_INFO("\n🔑 Generando códigos de activación..."))

        juegos = Juego.objects.all()
        total_codigos = 0

        for juego in juegos:
            # Generar entre 10-20 códigos por juego
            cantidad = random.randint(10, 20)

            for plataforma in juego.plataformas.all():
                for _ in range(cantidad):
                    CodigoActivacion.objects.create(
                        juego=juego,
                        plataforma=plataforma
                    )
                    total_codigos += 1

        self.stdout.write(self.style.SUCCESS(f"✓ {total_codigos} códigos de activación generados"))
