import os
from sqlalchemy import event
from sqlmodel import Session, create_engine
import sqlite3
from pathlib import Path

# si pas de variable d'env => base sqlite en local
BASE_DIR = Path(__file__).resolve().parent
DB_REPO_DIR = (BASE_DIR / ".." / "4a-isi-projet-db").resolve()
DEFAULT_DB_PATH = DB_REPO_DIR / "tp5.db"
DEFAULT_SQL_PATH = DB_REPO_DIR / "tp5.sql"

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH.as_posix()}")

# False obligatoir sinon erreur sur les threads
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


@event.listens_for(engine, "connect")
def activer_cles_etrangeres(dbapi_connection, _):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

def init_db():
    # Initialise tp5.db a partir de tp5.sql
    if DATABASE_URL.startswith("sqlite:///"):
        if not DEFAULT_SQL_PATH.exists():
            raise FileNotFoundError(f"Script SQL introuvable : {DEFAULT_SQL_PATH}")
        sql_script = DEFAULT_SQL_PATH.read_text(encoding="utf-8")
        connexion = sqlite3.connect(DEFAULT_DB_PATH)
        connexion.executescript(sql_script)
        connexion.close()


def get_session():
    with Session(engine) as session:
        yield session