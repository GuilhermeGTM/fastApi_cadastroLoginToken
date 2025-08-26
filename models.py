from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import timezone, datetime

USUARIO = 'root'
SENHA = '12345678'
HOST = 'localhost'
BANCO = 'aulafastapi'
PORT = '3306'

# Monta a string de conexão usando o driver pymysql para conectar ao MySQL.
CONN = f"mysql+pymysql://{USUARIO}:{SENHA}@{HOST}:{PORT}/{BANCO}"


# Cria o motor de conexão com o banco. O echo=True exibe os comandos SQL no terminal.
engine = create_engine(CONN, echo=True)
# Cria uma fábrica de sessões e inicia uma sessão para executar operações no banco.
Session = sessionmaker(bind=engine)
session = Session()
# Cria a classe base para os modelos ORM. Todas as tabelas devem herdar dela.
Base = declarative_base() 


class Pessoa(Base):
    __tablename__ = 'Pessoa'
    id = Column(Integer, primary_key=True)
    nome = Column(String(50))
    usuario = Column(String(20))
    senha = Column(String(10))


class Tokens(Base):
    __tablename__ = 'Tokens'
    id = Column(Integer, primary_key=True)
    id_pessoa = Column(Integer, ForeignKey('Pessoa.id'))
    token =  Column(String(100))
    data = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# Cria todas as tabelas definidas nos modelos
Base.metadata.create_all(engine)
