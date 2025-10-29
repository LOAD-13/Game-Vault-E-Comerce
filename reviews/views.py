from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from juegos.models import Juego
from .models import Review, VotoReview
from .forms import ReviewForm

@login_required
def agregar_review(request, juego_id):
    juego = get_object_or_404(Juego, id=juego_id)
    review_existente = Review.objects.filter(usuario=request.user, juego=juego).first()
    
    if review_existente:
        messages.info(request, "Ya has dejado una review para este juego.")
        return redirect('juegos:detalle', slug=juego.slug)
    
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.usuario = request.user
            review.juego = juego
            review.compra_verificada = False  # Se verificará pronto
            review.save()
            messages.success(request, "Gracias por tu review. Está pendiente de aprobación.")
            return redirect('juegos:detalle', slug=juego.slug)
    else:
        form = ReviewForm()
    
    return render(request, 'reviews/agregar.html', {'form': form, 'juego': juego})

@login_required
def votar_review(request, review_id, tipo):
    review = get_object_or_404(Review, id=review_id)
    voto_existente = VotoReview.objects.filter(usuario=request.user, review=review).first()
    
    if voto_existente:
        if voto_existente.tipo == tipo:
            messages.info(request, "Ya votaste esta review de esa forma.")
            return redirect('juegos:detalle', slug=review.juego.slug)
        else:
            voto_existente.tipo = tipo
            voto_existente.save()
            messages.success(request, "Tu voto ha sido actualizado.")
            return redirect('juegos:detalle', slug=review.juego.slug)
    
    VotoReview.objects.create(usuario=request.user, review=review, tipo=tipo)
    messages.success(request, "Gracias por votar esta review.")
    return redirect('juegos:detalle', slug=review.juego.slug)
