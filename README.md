# SMAT - Sistema de Monitoreo de Alerta Temprana

Sistema multiplataforma para la gestión de riesgos ante desastres naturales.
Desarrollado en la UNMSM - FISI, curso Desarrollo Basado en Plataformas 2026.

## Estructura del Proyecto
smat/
├── smat_backend/   # API REST con FastAPI + SQLite
└── mobile/         # App móvil con Flutter
## Requisitos

- Python 3.10+
- Flutter 3.x
- Git

## Instalación y Ejecución

### Backend

```bash
cd smat_backend
python -m venv venv
venv\Scripts\Activate.ps1        # Windows
pip install -r requeriments.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Documentación interactiva: http://127.0.0.1:8000/docs

### Mobile

```bash
cd mobile
flutter pub get
flutter run -d chrome
```

## Credenciales de prueba

- Usuario: `username`
- Contraseña: `password`

## Funcionalidades implementadas

- Login con JWT persistente (SharedPreferences)
- Listar estaciones de monitoreo
- Crear nueva estación (protegido con token)
- Editar estación (toca la estación en la lista)
- Eliminar estación (desliza a la izquierda)
- Pull-to-Refresh para actualizar la lista
- Manejo de errores de red con mensajes visuales
- Logout con limpieza de sesión

## Tecnologías

| Componente | Tecnología |
|------------|------------|
| Backend | FastAPI + SQLAlchemy + SQLite |
| Seguridad | JWT (python-jose) |
| Mobile | Flutter + Dart |
| Control de versiones | Git + GitHub |