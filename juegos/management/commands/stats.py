from django.core.management.base import BaseCommand
from juegos.models import Juego, Plataforma, Genero, Desarrolladora
from pedidos.models import CodigoActivacion, Pedido
from django.contrib.auth.models import User


class Command(BaseCommand):
    help = 'Muestra estadísticas de la base de datos'

    def handle(self, *args, **options):
        self.stdout.write(self.style.HTTP_INFO("\n" + "=" * 60))
        self.stdout.write(self.style.HTTP_INFO("   ESTADÍSTICAS DE GAMEVAULT"))
        self.stdout.write(self.style.HTTP_INFO("=" * 60 + "\n"))

        # Juegos
        total_juegos = Juego.objects.count()
        juegos_disponibles = Juego.objects.filter(disponible=True).count()
        juegos_destacados = Juego.objects.filter(destacado=True).count()

        self.stdout.write(self.style.SUCCESS(f"🎮 JUEGOS:"))
        self.stdout.write(f"   Total: {total_juegos}")
        self.stdout.write(f"   Disponibles: {juegos_disponibles}")
        self.stdout.write(f"   Destacados: {juegos_destacados}\n")

        # Plataformas y Géneros
        self.stdout.write(self.style.SUCCESS(f"📱 PLATAFORMAS: {Plataforma.objects.count()}"))
        self.stdout.write(self.style.SUCCESS(f"🎭 GÉNEROS: {Genero.objects.count()}"))
        self.stdout.write(self.style.SUCCESS(f"🏢 DESARROLLADORAS: {Desarrolladora.objects.count()}\n"))

        # Códigos
        codigos_disponibles = CodigoActivacion.objects.filter(usado=False, revocado=False).count()
        codigos_usados = CodigoActivacion.objects.filter(usado=True).count()
        codigos_revocados = CodigoActivacion.objects.filter(revocado=True).count()

        self.stdout.write(self.style.SUCCESS(f"🔑 CÓDIGOS DE ACTIVACIÓN:"))
        self.stdout.write(f"   Disponibles: {codigos_disponibles}")
        self.stdout.write(f"   Usados: {codigos_usados}")
        self.stdout.write(f"   Revocados: {codigos_revocados}\n")

        # Usuarios y Pedidos
        total_usuarios = User.objects.count()
        total_pedidos = Pedido.objects.count()
        pedidos_pagados = Pedido.objects.filter(estado='pagado').count()

        self.stdout.write(self.style.SUCCESS(f"👥 USUARIOS: {total_usuarios}"))
        self.stdout.write(self.style.SUCCESS(f"📦 PEDIDOS:"))
        self.stdout.write(f"   Total: {total_pedidos}")
        self.stdout.write(f"   Pagados: {pedidos_pagados}\n")

        self.stdout.write(self.style.HTTP_INFO("=" * 60 + "\n"))
