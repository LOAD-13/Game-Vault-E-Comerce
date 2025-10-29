import stripe
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from pedidos.models import Pedido
from django.utils import timezone

stripe.api_key = settings.STRIPE_SECRET_KEY

@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    event = None

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        # Invalid payload
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        return HttpResponse(status=400)

    # Handle the checkout.session.completed event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        pedido_id = session['metadata']['pedido_id']
        try:
            pedido = Pedido.objects.get(id=pedido_id)
            pedido.estado = 'pagado'
            pedido.pagado_en = timezone.now()
            pedido.save()
            pedido.marcar_como_pagado()  # Asigna códigos a cada item
            # Aquí enviar email a usuario con códigos (implementaremos luego)
        except Pedido.DoesNotExist:
            pass

    return HttpResponse(status=200)
