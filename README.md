# CineBox — Boletería simple con Django

Boletería minimal tipo cine para aprender **Django** end‑to‑end: entorno virtual, estructura de proyecto, modelos, vistas, templates, estáticos, admin, reservas con control transaccional y flujo de Git.

> **Estado actual (según tu proyecto):**  
> - **Python:** 3.10.12  
> - **Django:** 5.2.6  
> - **DB:** SQLite (desarrollo)  
> - **App:** `tickets` con `Movie`, `Screening`, `Seat`, `Booking`  
> - **Vistas:** `home` y `screening_detail` con transacciones (`with transaction.atomic()`) y `select_for_update()`  
> - **Templates:** `templates/tickets/{layout,home,screening_detail}.html`  
> - **Static:** `static/css/styles.css` con `STATIC_URL = '/static/'`  
> - **LANG/TZ:** `LANGUAGE_CODE = 'es-cl'`, `TIME_ZONE = 'America/Santiago'`

---

## 🚀 Funcionalidades

- Listado de **funciones** (screenings) por película.
- **Selección de asientos** por función y creación de **reserva**.
- Control transaccional con `with transaction.atomic()` y `Seat.objects.select_for_update()` (bloqueo real en PostgreSQL).
- **Django Admin** para películas, funciones, asientos y reservas.
- Plantillas y estilos **estáticos** simples.

---

## 📁 Estructura

```
cinebox/
├─ config/
│  ├─ settings.py
│  ├─ urls.py
│  ├─ asgi.py
│  └─ wsgi.py
├─ tickets/
│  ├─ admin.py
│  ├─ models.py
│  ├─ urls.py
│  └─ views.py
├─ templates/
│  └─ tickets/
│     ├─ layout.html
│     ├─ home.html
│     └─ screening_detail.html
├─ static/
│  └─ css/
│     └─ styles.css
├─ manage.py
├─ requirements.txt
└─ README.md
```

---

## ✅ Requisitos

- Python 3.10+
- `pip` y `venv`
- Git (recomendado)
- VS Code (opcional)

---

## ⚡️ Setup rápido

```bash
# 1) Crear y activar entorno virtual
python -m venv .venv
# Linux/macOS/WSL
source .venv/bin/activate
# Windows PowerShell
# .\.venv\Scripts\Activate.ps1

# 2) Instalar dependencias
pip install "Django>=5,<6"
pip freeze > requirements.txt

# 3) Migraciones
python manage.py makemigrations
python manage.py migrate

# 4) Crear superusuario para /admin
python manage.py createsuperuser

# 5) Levantar servidor
python manage.py runserver
```

- App: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

---

## 🔗 Rutas clave

- `/` — Lista funciones.
- `/screenings/<id>/` — Detalle de función + selección de asientos.
- `/admin/` — Panel administrativo.

---

## 🧱 Modelos (resumen)

- **Movie**: `title`, `duration_min`, `rating`, `description`
- **Screening**: `movie (FK)`, `starts_at`, `room`, `base_price`
- **Seat**: `screening (FK)`, `row`, `number`, `is_reserved` (único por función)
- **Booking**: `screening (FK)`, `customer_name`, `total_price`, `created_at`, `seats (M2M)`

**Concurrencia:** en `screening_detail` se usa `with transaction.atomic()` y `Seat.objects.select_for_update()` sobre los asientos seleccionados. En **SQLite** `select_for_update()` es no‑op (no bloquea); en **PostgreSQL** sí bloquea filas.

---

## 🖥️ Templates y Estáticos

En `config/settings.py` (tu proyecto ya lo tiene así o equivalente):

```python
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent.parent

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

LANGUAGE_CODE = "es-cl"
TIME_ZONE = "America/Santiago"
USE_I18N = True
USE_TZ = True
```

En `templates/tickets/layout.html`:

```html
{% load static %}
<link rel="stylesheet" href="{% static 'css/styles.css' %}">
```

---

## 🧪 Tests (opcional)

Ejemplo mínimo (`tickets/tests/test_booking.py`):

```python
from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from tickets.models import Movie, Screening, Seat, Booking

class BookingTests(TestCase):
    def setUp(self):
        m = Movie.objects.create(title="Test", duration_min=100)
        s = Screening.objects.create(movie=m, starts_at=timezone.now() + timedelta(hours=1))
        for n in range(1, 3):
            Seat.objects.create(screening=s, row="A", number=n)
        self.screening = s

    def test_cannot_double_reserve_flag(self):
        seat = self.screening.seats.first()
        b1 = Booking.objects.create(screening=self.screening, customer_name="Uno")
        seat.is_reserved = True
        seat.save()
        b1.seats.add(seat)
        self.assertTrue(seat.is_reserved)
```

Ejecutar:
```bash
python manage.py test
```

---

## 🐘 PostgreSQL (opcional)

```bash
pip install "psycopg[binary]"
pip freeze > requirements.txt
```

`config/settings.py`:

```python
DATABASES = {
  "default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": "cinebox",
    "USER": "postgres",
    "PASSWORD": "postgres",
    "HOST": "127.0.0.1",
    "PORT": "5432",
  }
}
```

> Para producción usa variables de entorno (no subas credenciales).

---

## 🌿 Flujo de Git sugerido

```bash
git init
git add .
git commit -m "chore: initial project"

# Ramas por feature
git checkout -b feat/seat-cancelation
# ...cambios...
git add -A
git commit -m "feat: allow canceling a booking and freeing seats"
git checkout main
git merge --no-ff feat/seat-cancelation -m "merge: seat cancelation feature"
```

Subida a GitHub:
```bash
git branch -M main
git remote add origin https://github.com/<tu_usuario>/cinebox.git
git push -u origin main
```

---

## 🧰 Troubleshooting (casos que te salieron)

- **`TemplateDoesNotExist: tickets.home.html`** → usar `"tickets/home.html"` (slash) y validar `TEMPLATES['DIRS']`.
- **`AttributeError: type object 'Seat' has no attribute 'select_for_update'`** → usar `Seat.objects.select_for_update()` y `pk__in=<lista>`.
- **`Atomic.__init__() missing 'savepoint' and 'durable'`** → usar `with transaction.atomic():` y evitar variables/módulos propios llamados `transaction`.

---

## 🗺️ Roadmap corto

- Cancelación de reservas (liberar asientos).
- Autenticación y compras ligadas a usuario.
- Precios por fila/zona, descuentos/políticas.
- Paginación y buscador de funciones.
- Integración de pagos (Stripe).
- Docker y despliegue.

---

⌨️ con ❤️ por [Abraham Lillo](https://github.com/toffycaluga)