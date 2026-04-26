from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# 1. Le decimos dónde guardar la base de datos.
#    "sqlite:///" significa que usamos SQLite.
#    "./smat.db" significa: en esta misma carpeta, un archivo llamado smat.db
SQLALCHEMY_DATABASE_URL = "sqlite:///./smat.db"

# 2. El "motor" es el que abre la conexión real con el archivo .db
#    check_same_thread=False es necesario para que FastAPI funcione bien con SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# 3. SessionLocal es una "fábrica" de sesiones.
#    Cada vez que hagamos una operación en la DB, creamos una sesión.
#    autocommit=False → los cambios no se guardan solos, tú decides cuándo
#    autoflush=False  → no envía los cambios a la DB hasta que hagas commit
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Base es la clase "padre" de todos los modelos.
#    Todos los modelos (tablas) heredarán de esta clase.
Base = declarative_base()

# 5. Esta función es una "dependencia" de FastAPI.
#    Abre una sesión, la entrega al endpoint, y la cierra al terminar.
#    Es como un mesero que te trae la conexión, espera, y luego recoge la mesa.
def get_db():
    db = SessionLocal()
    try:
        yield db       # "yield" entrega la sesión al endpoint que la pidió
    finally:
        db.close()     # Esto se ejecuta SIEMPRE, aunque haya un error
