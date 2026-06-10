# YoCode - Complete Setup and Usage Guide

**Version:** 2.9
**Last Updated:** February 4, 2026

Esta guia explica como configurar y ejecutar la aplicacion YoCode completamente, incluyendo todas las funcionalidades y comandos disponibles.

---

## Table of Contents

1. [Requisitos Previos](#requisitos-previos)
2. [Instalacion Paso a Paso](#instalacion-paso-a-paso)
3. [Configuracion del Entorno (.env)](#configuracion-del-entorno-env)
4. [Comandos de Django](#comandos-de-django)
5. [Acceder a la Aplicacion](#acceder-a-la-aplicacion)
6. [Funcionalidades Disponibles](#funcionalidades-disponibles)
7. [Configuracion de Servicios Externos](#configuracion-de-servicios-externos)
8. [Solucion de Problemas](#solucion-de-problemas)
9. [Despliegue en Produccion](#despliegue-en-produccion)

---

## Requisitos Previos

### Software Requerido

| Software | Version | Descarga |
|----------|---------|----------|
| Python | 3.11+ | https://www.python.org/downloads/ |
| pip | (incluido con Python) | - |
| Git | (opcional) | https://git-scm.com/downloads |
| VS Code | (recomendado) | https://code.visualstudio.com/ |

### Verificar Instalacion

```bash
# Verificar Python
python --version
# Debe mostrar: Python 3.11.x o superior

# Verificar pip
pip --version
```

---

## Instalacion Paso a Paso

### Paso 1: Clonar o Descargar el Proyecto

```bash
# Opcion 1: Clonar con Git
git clone https://github.com/tu-usuario/yocode.git
cd yocode

# Opcion 2: Descargar ZIP y extraer
# Navegar al directorio extraido
cd YoCode_V2/yocode
```

### Paso 2: Crear Entorno Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

> Sabras que esta activado cuando veas `(venv)` al inicio de la linea de comandos.

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar Variables de Entorno

```bash
# Copiar el archivo de ejemplo
copy .env.example .env  # Windows
cp .env.example .env    # Mac/Linux

# Editar .env con tus credenciales
```

### Paso 5: Crear Directorios Necesarios

```bash
# Windows
mkdir logs
mkdir media
mkdir media\lessons
mkdir staticfiles

# Mac/Linux
mkdir -p logs media/lessons staticfiles
```

### Paso 6: Ejecutar Migraciones

```bash
python manage.py migrate
```

### Paso 7: Crear Superusuario

```bash
python manage.py createsuperuser
```

Te pedira:
- **Username:** ej. `admin`
- **Email:** tu correo
- **Password:** minimo 8 caracteres

### Paso 8: Cargar Lecciones

```bash
python manage.py seed_lessons
```

### Paso 9: Iniciar el Servidor

```bash
python manage.py runserver
```

Abre tu navegador en: http://127.0.0.1:8000

---

## Configuracion del Entorno (.env)

### Archivo .env Minimo (Desarrollo)

```env
# Security
SECRET_KEY=django-insecure-tu-clave-secreta-aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Site
SITE_URL=http://localhost:8000

# Database (SQLite por defecto, no necesita configuracion)

# Stripe (modo test)
STRIPE_PUBLIC_KEY=pk_test_xxxxx
STRIPE_SECRET_KEY=sk_test_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx

# AI Assistant
GEMINI_API_KEY=tu-api-key-de-gemini

# Email (consola en desarrollo)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend

# Social Login (opcional)
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GITHUB_CLIENT_ID=
GITHUB_CLIENT_SECRET=
```

### Archivo .env Completo (Produccion)

```env
# Security
SECRET_KEY=tu-clave-secreta-muy-segura-de-50-caracteres
DEBUG=False
ALLOWED_HOSTS=tudominio.com,www.tudominio.com

# Site
SITE_URL=https://tudominio.com

# Database (PostgreSQL)
DB_ENGINE=django.db.backends.postgresql
DB_NAME=usuario$yocode
DB_USER=usuario
DB_PASSWORD=tu-password-de-base-de-datos
DB_HOST=usuario-1234.postgres.pythonanywhere-services.com
DB_PORT=10123

# Stripe (modo live)
STRIPE_PUBLIC_KEY=pk_live_xxxxx
STRIPE_SECRET_KEY=sk_live_xxxxx
STRIPE_WEBHOOK_SECRET=whsec_xxxxx

# AI Assistant
GEMINI_API_KEY=tu-api-key-de-gemini

# Email (SMTP)
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=tu-email@gmail.com
EMAIL_HOST_PASSWORD=tu-app-password
DEFAULT_FROM_EMAIL=YoCode <noreply@tudominio.com>
ADMIN_EMAIL=admin@tudominio.com

# Social Login
GOOGLE_CLIENT_ID=tu-google-client-id
GOOGLE_CLIENT_SECRET=tu-google-client-secret
GITHUB_CLIENT_ID=tu-github-client-id
GITHUB_CLIENT_SECRET=tu-github-client-secret
```

---

## Comandos de Django

### Comandos Basicos

```bash
# Iniciar servidor de desarrollo
python manage.py runserver

# Iniciar en puerto especifico
python manage.py runserver 8080

# Iniciar accesible en red local
python manage.py runserver 0.0.0.0:8000
```

### Comandos de Base de Datos

```bash
# Crear migraciones (despues de cambiar modelos)
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Ver estado de migraciones
python manage.py showmigrations

# Verificar conexion a base de datos
python manage.py check_database
```

### Comandos de Usuarios

```bash
# Crear superusuario
python manage.py createsuperuser

# Cambiar password de usuario
python manage.py changepassword <username>
```

### Comandos de Contenido

```bash
# Cargar/actualizar las 10 lecciones
python manage.py seed_lessons

# Configurar datos iniciales
python manage.py setup_initial_data
```

### Comandos de Archivos Estaticos

```bash
# Recolectar archivos estaticos (produccion)
python manage.py collectstatic

# Recolectar sin confirmacion
python manage.py collectstatic --noinput
```

### Comandos de Testing

```bash
# Ejecutar todos los tests
python manage.py test

# Ejecutar tests con detalle
python manage.py test --verbosity=2

# Ejecutar tests de una app especifica
python manage.py test apps.assistant

# Ejecutar test general
python manage.py general_test
```

### Comandos de Shell

```bash
# Abrir shell interactivo de Django
python manage.py shell

# Ejemplo: Ver todos los usuarios
>>> from django.contrib.auth.models import User
>>> User.objects.all()

# Ejemplo: Marcar usuario como pagado
>>> from apps.accounts.models import UserProfile
>>> profile = UserProfile.objects.get(user__username='usuario')
>>> profile.has_paid = True
>>> profile.save()
```

### Comandos de Utilidad

```bash
# Verificar configuracion del proyecto
python manage.py check

# Ver todas las URLs del proyecto
python manage.py show_urls  # (requiere django-extensions)

# Generar SECRET_KEY seguro
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## Acceder a la Aplicacion

### URLs Principales

| Pagina | URL | Acceso |
|--------|-----|--------|
| Landing Page | http://localhost:8000/ | Publico |
| Registro | http://localhost:8000/cuentas/registro/ | Publico |
| Login | http://localhost:8000/cuentas/iniciar-sesion/ | Publico |
| Dashboard | http://localhost:8000/curso/dashboard/ | Usuarios pagados |
| Lecciones | http://localhost:8000/curso/lecciones/ | Usuarios pagados |
| Asistente IA | http://localhost:8000/asistente/ | Usuarios pagados |
| Checkout | http://localhost:8000/pagos/checkout/ | Autenticados |
| Perfil | http://localhost:8000/cuentas/perfil/ | Autenticados |
| Admin Panel | http://localhost:8000/administracion/ | Administradores |
| Django Admin | http://localhost:8000/django-admin/ | Superusuarios |

### Flujo de Usuario

1. Usuario visita landing page
2. Se registra o inicia sesion
3. Completa pago de $99 USD
4. Accede al dashboard y lecciones
5. Usa el asistente IA para dudas
6. Completa quizzes de cada leccion
7. Obtiene certificado al terminar

---

## Funcionalidades Disponibles

### Para Usuarios

| Funcionalidad | Descripcion | Requisito |
|---------------|-------------|-----------|
| Registro | Crear cuenta con email | - |
| Login Social | Google / GitHub | Credenciales OAuth |
| Dashboard | Ver progreso del curso | Pago completado |
| 10 Lecciones | Contenido visual moderno | Pago completado |
| Asistente IA | Chat con YoCode AI (Gemini) | Pago + API Key |
| Quizzes | Evaluaciones por leccion | Pago completado |
| Certificado | PDF de finalizacion | 80% del curso |
| Recuperar Password | Via email | Configuracion SMTP |

### Para Administradores

| Funcionalidad | URL | Descripcion |
|---------------|-----|-------------|
| Panel Admin | /administracion/ | Gestion de contenido |
| Ver Usuarios | /administracion/usuarios/ | Lista de usuarios |
| Estadisticas | /administracion/analytics/ | Metricas del curso |
| Django Admin | /django-admin/ | Administracion avanzada |

---

## Configuracion de Servicios Externos

### 1. Stripe (Pagos)

1. Crear cuenta en https://stripe.com
2. Obtener API keys del Dashboard
3. Crear webhook apuntando a `/pagos/webhook/`
4. Configurar en `.env`

### 2. Google Gemini (IA)

1. Ir a https://aistudio.google.com/app/apikey
2. Crear API key
3. Configurar `GEMINI_API_KEY` en `.env`

### 3. Email (SMTP)

**Para Gmail:**
1. Habilitar 2FA en tu cuenta Google
2. Crear App Password en seguridad de Google
3. Usar App Password como `EMAIL_HOST_PASSWORD`

### 4. Social Login

**Google OAuth:**
1. Ir a https://console.cloud.google.com
2. Crear proyecto y habilitar OAuth
3. Configurar callback: `/cuentas/social/google/login/callback/`

**GitHub OAuth:**
1. Ir a https://github.com/settings/developers
2. Crear OAuth App
3. Configurar callback: `/cuentas/social/github/login/callback/`

---

## Solucion de Problemas

### Error: "python" no reconocido

```bash
# Usar python3 en lugar de python
python3 --version

# O agregar Python al PATH
```

### Error: ModuleNotFoundError

```bash
# Activar entorno virtual
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Reinstalar dependencias
pip install -r requirements.txt
```

### Error: Base de datos no existe

```bash
python manage.py migrate
```

### Error: CSRF verification failed

Verificar que `ALLOWED_HOSTS` incluye tu dominio en `.env`

### Error: Static files not found

```bash
python manage.py collectstatic --noinput
```

### Asistente IA no responde

1. Verificar `GEMINI_API_KEY` en `.env`
2. Verificar conexion a internet
3. Revisar logs en consola

### Social Login no funciona

1. Verificar credenciales OAuth en `.env`
2. Verificar URLs de callback correctas
3. Verificar que el Site tiene ID=1 en Django Admin

---

## Despliegue en Produccion

### PythonAnywhere (Recomendado)

1. **Crear cuenta Pro** en pythonanywhere.com

2. **Subir codigo**
   ```bash
   git clone https://github.com/tu-repo/yocode.git
   ```

3. **Crear virtualenv**
   ```bash
   mkvirtualenv yocode --python=python3.11
   pip install -r requirements.txt
   ```

4. **Configurar Web App**
   - Manual configuration
   - Python 3.11
   - Configurar WSGI

5. **Base de datos**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py seed_lessons
   ```

6. **Archivos estaticos**
   ```bash
   python manage.py collectstatic --noinput
   ```

7. **Configurar dominio y HTTPS**

### Checklist Final de Produccion

- [ ] DEBUG=False
- [ ] SECRET_KEY seguro
- [ ] Base de datos PostgreSQL configurada
- [ ] Stripe en modo Live
- [ ] Email SMTP configurado
- [ ] Gemini API key activo
- [ ] SSL/HTTPS habilitado
- [ ] Archivos estaticos recolectados

---

## Estructura del Proyecto

```
yocode/
├── apps/                    # Aplicaciones Django
│   ├── accounts/           # Autenticacion y usuarios
│   ├── assistant/          # Asistente IA (Gemini)
│   ├── content/            # Lecciones y progreso
│   ├── core/               # Utilidades compartidas
│   ├── landing/            # Pagina de inicio
│   ├── notifications/      # Notificaciones email
│   ├── payments/           # Integracion Stripe
│   └── quiz/               # Sistema de quizzes
├── static/                 # Archivos estaticos (dev)
├── staticfiles/            # Archivos estaticos (prod)
├── templates/              # Templates globales
├── media/                  # Archivos subidos
├── logs/                   # Logs de aplicacion
├── yocode/                 # Configuracion Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── .env                    # Variables de entorno
├── manage.py
├── requirements.txt
├── PRD_YoCode_v2.md       # Documentacion tecnica
├── bugs.md                # Estado de bugs/features
└── nextsteps.md           # Pasos para lanzamiento
```

---

## Contacto y Soporte

- **Documentacion Tecnica:** `PRD_YoCode_v2.md`
- **Estado del Proyecto:** `bugs.md`
- **Pasos de Lanzamiento:** `nextsteps.md`

---

*Ultima actualizacion: Febrero 2026 - Version 2.9*
