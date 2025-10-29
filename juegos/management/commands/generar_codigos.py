from django.core.management.base import BaseCommand
from juegos.models import Juego
from pedidos.models import CodigoActivacion


class Command(BaseCommand):
    help = 'Genera códigos de activación adicionales para juegos'

    def add_arguments(self, parser):
        parser.add_argument(
            'juego_slug',
            type=str,
            help='Slug del juego para generar códigos'
        )
        parser.add_argument(
            '--cantidad',
            type=int,
            default=10,
            help='Cantidad de códigos a generar por plataforma'
        )

    def handle(self, *args, **options):
        juego_slug = options['juego_slug']
        cantidad = options['cantidad']

        try:
            juego = Juego.objects.get(slug=juego_slug)
        except Juego.DoesNotExist:
            self.stdout.write(self.style.ERROR(f"✗ Juego '{juego_slug}' no encontrado"))
            return

        self.stdout.write(self.style.HTTP_INFO(f"\n🔑 Generando {cantidad} códigos para '{juego.nombre}'...\n"))

        total_generados = 0

        for plataforma in juego.plataformas.all():
            self.stdout.write(f"  📱 {plataforma.nombre}:")

            for i in range(cantidad):
                codigo = CodigoActivacion.objects.create(
                    juego=juego,
                    plataforma=plataforma
                )
                self.stdout.write(f"    {i+1}. {codigo.codigo}")
                total_generados += 1

        self.stdout.write(self.style.SUCCESS(f"\n✓ {total_generados} códigos generados exitosamente"))
