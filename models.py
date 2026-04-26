from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

# Esta clase representa la tabla "estaciones" en la base de datos.
# Cada atributo con Column() es una columna de la tabla.
class EstacionDB(Base):
    __tablename__ = "estaciones"   # Nombre real de la tabla en el archivo .db

    id = Column(Integer, primary_key=True, index=True)
    # primary_key=True → es el identificador único de cada fila
    # index=True → crea un índice para búsquedas más rápidas

    nombre = Column(String)        # Columna de texto
    ubicacion = Column(String)     # Columna de texto

    # "relationship" no es una columna en la DB.
    # Es una forma de acceder a las lecturas de esta estación fácilmente
    # desde Python: estacion.lecturas → te da todas sus lecturas
    lecturas = relationship("LecturaDB", back_populates="estacion")


# Esta clase representa la tabla "lecturas".
class LecturaDB(Base):
    __tablename__ = "lecturas"

    id = Column(Integer, primary_key=True, index=True)
    valor = Column(Float)          # Número decimal (temperatura, humedad, etc.)

    # ForeignKey vincula cada lectura a una estación.
    # Es como decir: "esta lectura pertenece a la estación con este id"
    estacion_id = Column(Integer, ForeignKey("estaciones.id"))

    # El lado inverso de la relación: lectura.estacion → te da la estación dueña
    estacion = relationship("EstacionDB", back_populates="lecturas")
