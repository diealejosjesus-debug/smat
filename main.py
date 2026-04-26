from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from datetime import datetime

import models
from database import engine, get_db

# ============================================================
# LÍNEA CRÍTICA: Lee los modelos y crea las tablas en smat.db
# Si las tablas ya existen, no hace nada (no borra tus datos)
# ============================================================
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="SMAT API Persistente")


# ========== ESQUEMAS PYDANTIC ==========
# Estos esquemas validan los datos que ENTRAN por el request.
# Son distintos a los modelos SQLAlchemy (que representan la DB).

class EstacionCreate(BaseModel):
    id: int
    nombre: str
    ubicacion: str

class LecturaCreate(BaseModel):
    estacion_id: int
    valor: float


# ========== ENDPOINTS ==========

# 1. Crear estación
@app.post("/estaciones/", status_code=201)
def crear_estacion(estacion: EstacionCreate, db: Session = Depends(get_db)):
    # Depends(get_db) le pide a FastAPI que abra una sesión de DB
    # y la pase como argumento "db" automáticamente

    nueva = models.EstacionDB(
        id=estacion.id,
        nombre=estacion.nombre,
        ubicacion=estacion.ubicacion
    )
    db.add(nueva)     # Prepara el INSERT (todavía no escribe en disco)
    db.commit()       # Escribe en disco (equivale a guardar en la lista antes)
    db.refresh(nueva) # Sincroniza el objeto con lo que quedó en la DB
    return {"status": "Estación creada", "data": nueva}


# 2. Listar estaciones
@app.get("/estaciones/")
def listar_estaciones(db: Session = Depends(get_db)):
    # SELECT * FROM estaciones
    return db.query(models.EstacionDB).all()


# 3. Listar lecturas
@app.get("/lecturas/")
def listar_lecturas(db: Session = Depends(get_db)):
    # SELECT * FROM lecturas
    return db.query(models.LecturaDB).all()


# 4. Registrar lectura
@app.post("/lecturas/", status_code=201)
def registrar_lectura(lectura: LecturaCreate, db: Session = Depends(get_db)):
    # Antes usabas: any(e.id == lectura.estacion_id for e in db_estaciones)
    # Ahora es una consulta SQL real:
    # SELECT * FROM estaciones WHERE id = lectura.estacion_id LIMIT 1
    estacion = db.query(models.EstacionDB).filter(
        models.EstacionDB.id == lectura.estacion_id
    ).first()  # .first() devuelve None si no encuentra nada

    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no encontrada")

    nueva_lectura = models.LecturaDB(
        valor=lectura.valor,
        estacion_id=lectura.estacion_id,
        timestamp=datetime.now()
    )
    db.add(nueva_lectura)
    db.commit()
    db.refresh(nueva_lectura)
    return {"status": "Lectura recibida", "data": nueva_lectura}


# 5. Nivel de riesgo (tu lógica original, ahora con datos de la DB)
@app.get("/estaciones/{id}/riesgo")
def obtener_riesgo(id: int, db: Session = Depends(get_db)):
    # Validar existencia
    estacion = db.query(models.EstacionDB).filter(
        models.EstacionDB.id == id
    ).first()
    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no encontrada")

    # SELECT * FROM lecturas WHERE estacion_id = id
    lecturas = db.query(models.LecturaDB).filter(
        models.LecturaDB.estacion_id == id
    ).all()

    if not lecturas:
        return {"id": id, "nivel": "SIN DATOS", "valor": 0}

    # Tu misma lógica de riesgo, sin cambios
    ultima = lecturas[-1].valor
    if ultima > 20:
        nivel = "PELIGRO"
    elif ultima > 10:
        nivel = "ALERTA"
    else:
        nivel = "NORMAL"

    return {"id": id, "valor": ultima, "nivel": nivel}


# 6. Historial y promedio (tu reto original, ahora con DB)
@app.get("/estaciones/{id}/historial")
def historial_y_promedio(id: int, db: Session = Depends(get_db)):
    # Validar existencia
    estacion = db.query(models.EstacionDB).filter(
        models.EstacionDB.id == id
    ).first()
    if not estacion:
        raise HTTPException(status_code=404, detail="Estación no encontrada")

    # SELECT * FROM lecturas WHERE estacion_id = id
    lecturas = db.query(models.LecturaDB).filter(
        models.LecturaDB.estacion_id == id
    ).all()

    if not lecturas:
        return {
            "estacion_id": id,
            "lecturas": [],
            "conteo": 0,
            "promedio": 0.0
        }

    # Tu misma lógica de promedio, sin cambios
    valores = [l.valor for l in lecturas]
    promedio = sum(valores) / len(valores)

    return {
        "estacion_id": id,
        "lecturas": [
            {"valor": l.valor, "timestamp": l.timestamp}
            for l in lecturas
        ],
        "conteo": len(valores),
        "promedio": round(promedio, 2)
    }
