from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, LargeBinary
from backend.app.database import Base

class Prontuario(Base):
    __tablename__ = 'prontuarios'
    id = Column(Integer, primary_key=True)
    consulta_id = Column(Integer, ForeignKey('consultas.id'), nullable=False)
    autor_id = Column(Integer, ForeignKey('usuarios.id'), nullable=False)
    anamnese = Column(Text, nullable=False)
    diagnostico = Column(Text, nullable=False)
    prescricao = Column(Text, nullable=False)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Exame(Base):
    __tablename__ = 'exames'
    id = Column(Integer, primary_key=True)
    prontuario_id = Column(Integer, ForeignKey('prontuarios.id'), nullable=False)
    nome = Column(String(255), nullable=False)
    conteudo = Column(LargeBinary, nullable=False)

class Pagamento(Base):
    __tablename__ = 'pagamentos'
    id = Column(Integer, primary_key=True)
    consulta_id = Column(Integer, ForeignKey('consultas.id'), nullable=False, unique=True)
    valor_centavos = Column(Integer, nullable=False)
    forma = Column(String(30), nullable=False)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Auditoria(Base):
    __tablename__ = 'auditoria'
    id = Column(Integer, primary_key=True)
    usuario_id = Column(Integer, nullable=False)
    acao = Column(String(100), nullable=False)
    registro_id = Column(Integer, nullable=False)
    criado_em = Column(DateTime, default=lambda: datetime.now(timezone.utc))
