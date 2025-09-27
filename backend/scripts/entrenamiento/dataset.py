#-----------------/Fase 3/-----------------

from sqlalchemy.orm import Session
from backend.app.database import SessionLocal
from backend.app.models import Reporte
import pandas as pd

def obtener_dataset():
    db: Session = SessionLocal()
    reportes = db.query(Reporte).all()

    data = [
        {
            "tipo": r.tipo,
            "descripcion": r.descripcion,
            "latitud": r.latitud,
            "longitud": r.longitud,
        }
        for r in reportes
    ]
    df = pd.DataFrame(data)
    return df

#-----------------/Fase 3/-----------------