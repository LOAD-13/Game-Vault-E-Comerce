# 🎮 GameVault

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Django](https://img.shields.io/badge/Django-5.2.7-green)
![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.0-38bdf8)
![Stripe](https://img.shields.io/badge/Stripe-Payments-635bff)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

Tienda de videojuegos digitales moderna y completa, desarrollada con **Django**, **Tailwind CSS** y **Stripe** para pagos seguros. Una experiencia de compra fluida con biblioteca personal, sistema de reviews y gestión avanzada de pedidos.

---

## ✨ Características Principales

- 🛒 **Sistema de Compras Completo** - Carrito, checkout y pagos seguros con Stripe
- 🔐 **Autenticación Avanzada** - Sistema de usuarios con perfiles personalizables y avatares
- 📚 **Biblioteca Personal** - Acceso instantáneo a tus juegos comprados con códigos de activación
- ⭐ **Sistema de Reviews** - Deja reseñas verificadas y vota la utilidad de opiniones de otros usuarios
- ❤️ **Wishlist Inteligente** - Guarda tus juegos favoritos para comprar después
- 🔍 **Búsqueda Avanzada** - Filtra por género, plataforma, precio y más
- 💳 **Pagos Seguros** - Integración completa con Stripe Checkout y webhooks
- 📱 **Totalmente Responsive** - Diseño adaptable a cualquier dispositivo
- ⚡ **Admin Personalizado** - Panel de administración con funcionalidades avanzadas
- 🎨 **Diseño Moderno** - Interfaz gaming con Tailwind CSS y Alpine.js

---

## 🚀 Demo en Vivo

🔗 **[Ver Demo en jloadenegri.org](https://jloadenegri.org)** *(próximamente)*

---

## 🛠️ Stack Tecnológico

| Tecnología | Descripción |
|------------|-------------|
| **Framework** | Django 5.2.7 |
| **Lenguaje** | Python 3.10+ |
| **Base de Datos** | SQLite (dev) / PostgreSQL (prod) |
| **Estilos** | Tailwind CSS 3 |
| **JavaScript** | Alpine.js |
| **Pagos** | Stripe API |
| **Deployment** | Cloudflare |

---

## 📋 Requisitos Previos

- 🐍 Python 3.10 o superior
- 📦 pip (gestor de paquetes de Python)
- 🟢 Node.js y npm (para compilar Tailwind CSS)
- 💳 Cuenta de Stripe (modo test para desarrollo)
- 🔧 Git

---

## 🔧 Instalación y Configuración

### 1️⃣ Clona el repositorio

```bash
git clone https://github.com/LOAD-13/gamevault.git
cd gamevault
```

### 2️⃣ Crea un entorno virtual

```bash
# Crear entorno virtual
python -m venv venv

# Activar en Windows
venv\Scripts\activate

# Activar en Linux/Mac
source venv/bin/activate
```

### 3️⃣ Instala las dependencias de Python

```bash
pip install -r requirements.txt
```

### 4️⃣ Instala las dependencias de Node.js (para Tailwind)

```bash
npm install
```

### 5️⃣ Configura las variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
# Django
SECRET_KEY=tu-clave-secreta-super-larga-y-aleatoria-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de datos
DATABASE_URL=sqlite:///db.sqlite3

# Stripe (modo test)
STRIPE_PUBLIC_KEY=pk_test_tu_clave_publica
STRIPE_SECRET_KEY=sk_test_tu_clave_secreta
STRIPE_WEBHOOK_SECRET=whsec_tu_webhook_secret

# Email (opcional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=tu_email@gmail.com
EMAIL_HOST_PASSWORD=tu_app_password
EMAIL_USE_TLS=True
```

### 🔑 Cómo obtener tus claves de Stripe

1. Ve a [Stripe Dashboard](https://dashboard.stripe.com/)
2. Regístrate o inicia sesión
3. Navega a **Developers → API keys**
4. Copia la **Publishable key** (`pk_test_...`) y **Secret key** (`sk_test_...`)
5. Para el webhook secret:
   - Ve a **Developers → Webhooks**
   - Crea un endpoint apuntando a tu URL (usa ngrok para desarrollo local)
   - Selecciona el evento `checkout.session.completed`
   - Copia el **Signing secret** (`whsec_...`)

⚠️ **Importante**: Nunca compartas tus claves secretas públicamente ni las subas a GitHub.

### 6️⃣ Ejecuta las migraciones

```bash
python manage.py migrate
```

### 7️⃣ Crea un superusuario

```bash
python manage.py createsuperuser
```

### 8️⃣ Compila Tailwind CSS

En una terminal separada:

```bash
npm run dev:css
```

### 9️⃣ Inicia el servidor de desarrollo

```bash
python manage.py runserver
```

### 🔟 Configura ngrok (para webhooks en local)

```bash
ngrok http 8000
```

Copia la URL de ngrok y úsala en tu webhook de Stripe.

### 1️⃣1️⃣ Abre tu navegador

Navega a **http://localhost:8000**

---

## 📁 Estructura del Proyecto

```
gamevault/
├── gamevault/              # Configuración del proyecto
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── juegos/                 # App principal de juegos
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── templates/
│
├── usuarios/               # Sistema de autenticación
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── templates/
│
├── carrito/                # Carrito de compras
│   ├── models.py
│   ├── views.py
│   └── context_processors.py
│
├── pedidos/                # Gestión de pedidos
│   ├── models.py
│   ├── views.py
│   └── templates/
│
├── pagos/                  # Integración Stripe
│   ├── views.py            # Webhooks
│   └── urls.py
│
├── reviews/                # Sistema de reviews
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   └── templates/
│
├── templates/              # Templates globales
│   ├── base.html
│   └── partials/
│
├── static/                 # Archivos estáticos
│   ├── css/
│   ├── js/
│   └── images/
│
├── media/                  # Archivos subidos
│   ├── covers/
│   ├── screenshots/
│   └── avatars/
│
├── .env                    # Variables de entorno
├── .gitignore
├── manage.py
├── requirements.txt
├── tailwind.config.js
└── README.md
```

---

## 🎯 Guía de Uso

### 👨‍💼 Panel de Administración

1. Accede a **http://localhost:8000/admin**
2. Inicia sesión con tu superusuario
3. Gestiona:
   - 🎮 Juegos, géneros, plataformas
   - 🏢 Desarrolladoras
   - 📸 Screenshots y requisitos
   - 👥 Usuarios y perfiles
   - 📦 Pedidos y códigos de activación
   - ⭐ Reviews y moderación

### 👤 Como Usuario

1. **Registrarse**: Crea una cuenta en `/usuarios/registro/`
2. **Explorar Catálogo**: Navega por juegos en `/juegos/catalogo/`
3. **Ver Detalles**: Click en cualquier juego para ver info completa
4. **Agregar al Carrito**: Click en "Agregar al Carrito"
5. **Checkout**: Procede al pago con Stripe
6. **Recibir Códigos**: Automáticamente tras el pago exitoso
7. **Biblioteca**: Accede a tus juegos en `/usuarios/biblioteca/`
8. **Dejar Reviews**: Comparte tu opinión en la página del juego

### 💳 Tarjetas de Prueba Stripe

Para probar pagos en modo test, usa estas tarjetas:

| Escenario | Número de Tarjeta | Resultado |
|-----------|-------------------|-----------|
| ✅ Pago exitoso | `4242 4242 4242 4242` | Aprobado |
| ❌ Pago rechazado | `4000 0000 0000 0002` | Declinado |

- **Fecha**: Cualquier fecha futura
- **CVC**: Cualquier 3 dígitos
- **ZIP**: Cualquier 5 dígitos

---

## 🏗️ Build para Producción

### 1. Compila Tailwind CSS

```bash
npm run build:css
```

### 2. Recolecta archivos estáticos

```bash
python manage.py collectstatic
```

### 3. Configura variables de entorno de producción

```env
DEBUG=False
ALLOWED_HOSTS=tu-dominio.com,www.tu-dominio.com
DATABASE_URL=postgres://user:password@host:port/database
STRIPE_PUBLIC_KEY=pk_live_...
STRIPE_SECRET_KEY=sk_live_...
```

### 4. Configura el servidor web

**Gunicorn** (recomendado):

```bash
pip install gunicorn
gunicorn gamevault.wsgi:application
```

**Nginx** como proxy inverso (configuración recomendada)

### 5. Configura el webhook en Stripe

Apunta a `https://tu-dominio.com/pagos/webhook/`

---

## 🔒 Seguridad

- ✅ **CSRF Protection** habilitado
- ✅ **XSS Protection** con Django templates
- ✅ **SQL Injection Protection** con Django ORM
- ✅ **Contraseñas hasheadas** con PBKDF2
- ✅ **HTTPS obligatorio** en producción
- ✅ **Validación de webhooks** con Stripe signatures
- ✅ **Variables sensibles** en `.env`

---

## 🧰 Comandos Esenciales

```bash
# Iniciar servidor de desarrollo
python manage.py runserver

# Crear migraciones
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Compilar Tailwind (desarrollo)
npm run dev:css

# Compilar Tailwind (producción)
npm run build:css

# Recolectar archivos estáticos
python manage.py collectstatic

# Ejecutar tests
python manage.py test

# Iniciar shell de Django
python manage.py shell
```

---

## 🧪 Testing

```bash
# Ejecutar todos los tests
python manage.py test

# Ejecutar tests de una app específica
python manage.py test juegos

# Ejecutar con cobertura
coverage run --source='.' manage.py test
coverage report
```

---

## 🗺️ Roadmap

- [ ] Sistema de logros y badges
- [ ] Chat en vivo de soporte
- [ ] Notificaciones push
- [ ] Modo oscuro/claro
- [ ] Soporte multi-idioma (i18n)
- [ ] API REST pública con Django REST Framework
- [ ] App móvil con React Native
- [ ] Sistema de recomendaciones con ML
- [ ] Integración con Discord
- [ ] Sistema de cupones y descuentos

---

## 📸 Capturas de Pantalla

*(Próximamente)*

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas! Si tienes ideas para mejorar el proyecto:

1. Haz fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

### 📝 Guías de Contribución

- Sigue las convenciones de código de Django
- Escribe tests para nuevas funcionalidades
- Actualiza la documentación según sea necesario
- Mantén los commits atómicos y descriptivos

---

## 📞 Soporte

Si encuentras algún bug o tienes alguna pregunta:

- 🐛 Abre un [Issue en GitHub](https://github.com/LOAD-13/gamevault/issues)
- 📧 Contacto: tu-email@ejemplo.com
- 💬 Discord: *(próximamente)*

---

## 🙏 Agradecimientos

- [Django](https://www.djangoproject.com/) por el increíble framework
- [Stripe](https://stripe.com/) por la integración de pagos
- [Tailwind CSS](https://tailwindcss.com/) por el sistema de diseño
- [Alpine.js](https://alpinejs.dev/) por la reactividad
- [RAWG API](https://rawg.io/apidocs) por los datos de juegos

---

## 👨‍💻 Autor

**Joaquín Loa Denegri**

- 🌐 Portfolio: [jloadenegri.org](https://jloadenegri.org)
- 💼 GitHub: [@LOAD-13](https://github.com/LOAD-13)
- 🎮 Proyecto: [GameVault](https://github.com/LOAD-13/gamevault)

---

## ⭐ Dale una Estrella

Si te gustó este proyecto, **considera darle una estrella en GitHub**!  
Tu apoyo ayuda a impulsar el desarrollo de más proyectos como este.

[![GitHub stars](https://img.shields.io/github/stars/LOAD-13/gamevault?style=social)](https://github.com/LOAD-13/gamevault/stargazers)

---

## 📝 Licencia

Este proyecto está bajo la **MIT License**.

```
MIT License

Copyright (c) 2025 Joaquín Loa Denegri

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<div align="center">

**Hecho con ❤️ y ☕ por [Joaquín Loa Denegri](https://github.com/LOAD-13)**

*Transforma tu pasión por los juegos en una experiencia de compra única*

</div>