# OCT Backend API

API REST de FastAPI para gestionar usuarios, autenticacion, dispositivos,
perfiles y recetas. Utiliza MongoDB a traves de Motor y JWT para la
autenticacion.

## Requisitos

- Python 3.10 o superior
- MongoDB o MongoDB Atlas
- Dependencias indicadas en `requirements.txt`

## Instalacion

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

## Configuracion

Configura estas variables de entorno:

| Variable | Obligatoria | Predeterminado | Descripcion |
| --- | --- | --- | --- |
| `MONGO_URI` | Si | - | URI de conexion a MongoDB |
| `MONGO_DATABASE` | No | `saas_manager` | Nombre de la base de datos |
| `SECRET_KEY` | Si para generar tokens JWT | - | Clave usada para firmar los tokens |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `1440` | Duracion del token de acceso |
| `PORT` | No | `8000` | Puerto usado al ejecutar localmente |

Ejemplo para PowerShell:

```powershell
$env:MONGO_URI = "mongodb://localhost:27017"
$env:MONGO_DATABASE = "saas_manager"
$env:SECRET_KEY = "cambia-esta-clave"
$env:ACCESS_TOKEN_EXPIRE_MINUTES = "1440"
```

## Ejecucion

Desde la raiz del proyecto:

```powershell
uvicorn main:app --reload
```

La API quedara disponible en `http://localhost:8000`. La documentacion
interactiva se encuentra en:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Archivo de entrada

- `main.py`: punto de entrada compatible con Uvicorn.
- `backend/app.py`: crea y configura la aplicacion FastAPI.
- `backend/routes.py`: define los endpoints REST y el WebSocket.
- `backend/schemas.py`: contiene los modelos Pydantic.
- `backend/database.py`: administra la conexion a MongoDB.
- `backend/security.py`: implementa hashes de contraseña y tokens JWT.
- `backend/__init__.py`: marca `backend` como un paquete Python. Puede
  conservarse vacio o con una breve documentacion; no contiene logica de
  negocio.
- `clases.py`: conserva compatibilidad con imports antiguos y reexporta los
  modelos definidos en `backend/schemas.py`.

## Endpoints principales

| Metodo | Ruta | Descripcion |
| --- | --- | --- |
| `GET` | `/` | Comprobacion de estado |
| `POST` | `/api/auth/register` | Registro de usuarios |
| `POST` | `/api/auth/login` | Inicio de sesion y emision de JWT |
| `POST` | `/api/users` | Crear o actualizar un usuario |
| `GET` | `/api/users/{id_usuario}` | Consultar un usuario |
| `POST` | `/api/devices` | Registrar o actualizar un dispositivo |
| `GET` | `/api/users/{id_usuario}/devices` | Listar dispositivos de un usuario |
| `POST` | `/api/profiles/update` | Crear o actualizar un perfil |
| `GET` | `/api/profiles/{id_controlador}` | Consultar un perfil |
| `POST` | `/api/recipes` | Crear una receta |
| `GET` | `/api/recipes` | Listar recetas, opcionalmente filtradas |
| `GET` | `/api/recipes/{id_receta}` | Consultar una receta |
| `PUT` | `/api/recipes/{id_receta}` | Actualizar una receta |
| `DELETE` | `/api/recipes/{id_receta}` | Eliminar una receta |
| `WS` | `/ws/agent` | Canal WebSocket para mensajes de agentes |

## Ejemplo rapido

```powershell
curl.exe http://localhost:8000/
```

Respuesta esperada:

```json
{
  "status": "online",
  "message": "API publica y abierta funcionando correctamente."
}
```

## Despliegue

El archivo `render.yaml` configura el despliegue en Render. Deben establecerse
los valores de `MONGO_URI` y `SECRET_KEY` en el entorno del servicio.
