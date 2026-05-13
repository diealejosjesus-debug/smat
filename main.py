from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from datetime import datetime

import models
from database import engine, get_db
from auth import crear_token_acceso, obtener_identidad_actual

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SMAT - Sistema de Monitoreo de Alerta Temprana",
    description="""
API robusta para la gestión y monitoreo de desastres naturales.
Permite la telemetría de sensores en tiempo real y el cálculo de niveles de riesgo.

**Entidades principales:**
* **Estaciones:** Puntos de monitoreo físico.
* **Lecturas:** Datos capturados por sensores.
* **Riesgos:** Análisis de criticidad basado en umbrales.
""",
    version="1.0.0",
    contact={
        "name": "Soporte Técnico SMAT - FISI",
        "url": "http://fisi.unmsm.edu.pe",
        "email": "desarrollo.smat@unmsm.edu.pe",
    },
    license_info={
        "name": "Apache 2.0",
        "url": "https://www.apache.org/licenses/LICENSE-2.0.html",
    },
)

# ========== CORS ==========
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ========== ESQUEMAS PYDANTIC ==========
class EstacionCreate(BaseModel):
    id: int
    nombre: str
    ubicacion: str

class LecturaCreate(BaseModel):
    estacion_id: int
    valor: float


# ========== ENDPOINTS ==========

# 0. Login - obtener token
@app.post("/token", tags=["Seguridad"],
    summary="Obtener token de acceso",
    description="Genera un JWT válido por 30 minutos para autenticar las operaciones críticas.")
async def login_para_obtener_token():
    token = crear_token_acceso({"sub": "admin_smat"})
    return {"access_token": token, "token_type": "bearer"}


# 1. Crear estación (PROTEGIDO)
@app.post("/estaciones/", status_code=201,
    tags=["Gestión de Infraestructura"],
    summary="Registrar una nueva estación de monitoreo",
    description="Inserta una estación física en la base de datos. Requiere token JWT.")
def crear_estacion(
    estacion: EstacionCreate,
    db: Session = Depends(get_db),
    usuario: str = Depends(obtener_identidad_actual)
):
    nueva = models.EstacionDB(
        id=estacion.id,
        nombre=estacion.nombre,
        ubicacion=estacion.ubicacion
    )
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return {"status": "Estación creada", "data": nueva}


# 2. Listar estaciones
@app.get("/estaciones/",
    tags=["Gestión de Infraestructura"],
    summary="Listar todas las estaciones",
    description="Retorna la lista completa de estaciones registradas.")
def listar_estaciones(db: Session = Depends(get_db)):
    return db.query(models.EstacionDB).all()


# 3. Listar lecturas
@app.get("/lecturas/",
    tags=["Telemetría de Sensores"],
    summary="Listar todas las lecturas",
    description="Retorna todas las lecturas de sensores registradas.")
def listar_lecturas(db: Session = Depends(get_db)):
    return db.query(models.LecturaDB).all()


# 4. Registrar lectura (PROTEGIDO + validación cruzada)
@app.post("/lecturas/", status_code=201,
    tags=["Telemetría de Sensores"],
    summary="Recibir datos de telemetría",
    description="Registra una lectura. Valida token JWT y existencia de la estación.")
def registrar_lectura(
    lectura: LecturaCreate,
    db: Session = Depends(get_db),
    usuario: str = Depends(obtener_identidad_actual)
):
    estacion_db = db.query(models.EstacionDB).filter(
        models.EstacionDB.id == lectura.estacion_id
    ).first()

    if not estacion_db:
        raise HTTPException(
            status_code=404,
            detail="Error de Integridad: La estación no existe en la base de datos."
        )

    nueva_lectura = models.LecturaDB(
        valor=lectura.valor,
        estacion_id=lectura.estacion_id,
        timestamp=datetime.now()
    )
    db.add(nueva_lectura)
    db.commit()
    db.refresh(nueva_lectura)
    return {"status": "Lectura recibida", "data": nueva_lectura}


# 5. Nivel de riesgo
@app.get("/estaciones/{id}/riesgo", tags=["Análisis de Riesgo"])
def obtener_riesgo(id: int, db: Session = Depends(get_db)):
    # ... (mismo código inicial de búsqueda)
    
    ultima = lecturas[-1].valor
    
    # Ajuste según el Reto del Lab 
    if ultima > 50:
        nivel = "PELIGRO" # Rojo en la App
    else:
        nivel = "NORMAL"  # Verde en la App

    return {"id": id, "valor": ultima, "nivel": nivel}


# 6. Historial y promedio
@app.get("/estaciones/{id}/historial",
    tags=["Reportes Históricos"],
    summary="Ver historial de lecturas",
    description="Retorna conteo total y promedio de lecturas de una estación.",
    responses={404: {"description": "Estación no encontrada"}})
def historial_y_promedio(id: int, db: Session = Depends(get_db)):
    estacion = db.query(models.EstacionDB).filter(
        models.EstacionDB.id == id
    ).first()
    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no encontrada")

    lecturas = db.query(models.LecturaDB).filter(
        models.LecturaDB.estacion_id == id
    ).all()

    if not lecturas:
        return {"estacion_id": id, "lecturas": [], "conteo": 0, "promedio": 0.0}

    valores = [l.valor for l in lecturas]
    promedio = sum(valores) / len(valores)

    return {
        "estacion_id": id,
        "lecturas": [{"valor": l.valor, "timestamp": l.timestamp} for l in lecturas],
        "conteo": len(valores),
        "promedio": round(promedio, 2)
    }


# 7. Dashboard de estadísticas
@app.get("/estaciones/stats",
    tags=["Auditoría"],
    summary="Resumen ejecutivo del sistema",
    description="Dashboard: total de estaciones, total de lecturas e identificación del punto crítico máximo.")
def estadisticas_sistema(db: Session = Depends(get_db)):
    total_estaciones = db.query(func.count(models.EstacionDB.id)).scalar()
    total_lecturas = db.query(func.count(models.LecturaDB.id)).scalar()
    valor_maximo = db.query(func.max(models.LecturaDB.valor)).scalar()
    lectura_critica = db.query(models.LecturaDB).filter(
        models.LecturaDB.valor == valor_maximo
    ).first()
    return {
        "total_estaciones": total_estaciones,
        "total_lecturas": total_lecturas,
        "punto_critico": {
            "estacion_id": lectura_critica.estacion_id if lectura_critica else None,
            "valor_maximo": valor_maximo
        }
    }
    # 8. Actualizar estación (PROTEGIDO) - Requerido por Paso 1 del Lab [cite: 27]
@app.put("/estaciones/{id}", 
    tags=["Gestión de Infraestructura"],
    summary="Actualizar datos de una estación",
    description="Modifica el nombre o ubicación de una estación existente. Requiere token JWT.")
def editar_estacion(
    id: int, 
    estacion_data: EstacionCreate, 
    db: Session = Depends(get_db),
    usuario: str = Depends(obtener_identidad_actual)
):
    estacion_db = db.query(models.EstacionDB).filter(models.EstacionDB.id == id).first()
    
    if not estacion_db:
        raise HTTPException(status_code=404, detail="Estación no encontrada")

    # Actualizamos los campos [cite: 43]
    estacion_db.nombre = estacion_data.nombre
    estacion_db.ubicacion = estacion_data.ubicacion
    
    db.commit()
    db.refresh(estacion_db)
    return {"status": "Estación actualizada", "data": estacion_db}


# 9. Eliminar estación (PROTEGIDO) - Requerido por Paso 1 del Lab [cite: 18, 19]
@app.delete("/estaciones/{id}", 
    tags=["Gestión de Infraestructura"],
    summary="Eliminar una estación",
    description="Borra permanentemente una estación de la base de datos. Requiere token JWT.")
def eliminar_estacion(
    id: int, 
    db: Session = Depends(get_db),
    usuario: str = Depends(obtener_identidad_actual)
):
    estacion_db = db.query(models.EstacionDB).filter(models.EstacionDB.id == id).first()
    
    if not estacion_db:
        raise HTTPException(status_code=404, detail="Estación no encontrada")

    db.delete(estacion_db)
    db.commit()
    return {"status": "Estación eliminada", "id": id}