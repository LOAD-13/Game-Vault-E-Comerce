from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import RegistroForm
from django.contrib.auth.forms import AuthenticationForm

def login_view(request):
    if request.user.is_authenticated:
        return redirect('usuarios:perfil')
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, "Bienvenido/a de nuevo, {}!".format(user.username))
        return redirect('usuarios:perfil')
    return render(request, 'usuarios/login.html', {'form': form})

def registro_view(request):
    if request.user.is_authenticated:
        return redirect('usuarios:perfil')
    form = RegistroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Registro exitoso. ¡Bienvenido/a a GameVault!")
        return redirect('usuarios:perfil')
    return render(request, 'usuarios/registro.html', {'form': form})

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "Has cerrado sesión correctamente.")
    return redirect('juegos:home')

@login_required
def perfil_view(request):
    perfil = request.user.perfil
    return render(request, 'usuarios/perfil.html', {'perfil': perfil})

@login_required
def biblioteca_view(request):
    from pedidos.models import Pedido
    pedidos = Pedido.objects.filter(usuario=request.user, estado='pagado').select_related('usuario').prefetch_related('items__juego', 'items__codigo_activacion')
    biblioteca = []
    for pedido in pedidos:
        for item in pedido.items.all():
            biblioteca.append(item)
    return render(request, 'usuarios/biblioteca.html', {'biblioteca': biblioteca})

@login_required
def wishlist_view(request):
    wishlist = request.user.wishlist.select_related('juego')
    return render(request, 'usuarios/wishlist.html', {'wishlist': wishlist})


