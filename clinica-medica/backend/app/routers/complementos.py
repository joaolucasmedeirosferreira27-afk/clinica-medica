from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import Response
from pydantic import BaseModel, Field
from typing import Literal
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models.complementos import Prontuario, Exame, Pagamento, Auditoria
from backend.app.models.consulta import Consulta
from backend.app.models.usuario import Usuario
from backend.app.schemas.usuario import UsuarioCreate, UsuarioResponse
from backend.app.security.auth import exigir_perfis, hash_senha

router = APIRouter()
clinico = exigir_perfis('medico')
gestao = exigir_perfis('administrador', 'recepcao')
admin = exigir_perfis('administrador')

class Registro(BaseModel):
    consulta_id: int = Field(gt=0)
    anamnese: str = Field(min_length=1, max_length=10000)
    diagnostico: str = Field(min_length=1, max_length=10000)
    prescricao: str = Field(max_length=10000)

class Cobranca(BaseModel):
    consulta_id: int = Field(gt=0)
    valor_centavos: int = Field(gt=0, le=100000000)
    forma: Literal['pix', 'dinheiro', 'cartao']

def obter(db, modelo, id):
    item = db.get(modelo, id)
    if item is None:
        raise HTTPException(404, 'Registro não encontrado.')
    return item

def log(db, usuario, acao, id):
    db.add(Auditoria(usuario_id=usuario.id, acao=acao, registro_id=id))

def serializar(item, campos):
    return {campo: getattr(item, campo) for campo in campos.split()}

@router.post('/prontuarios', status_code=201)
def criar_prontuario(dados: Registro, db: Session = Depends(get_db), usuario=Depends(clinico)):
    obter(db, Consulta, dados.consulta_id)
    item = Prontuario(**dados.model_dump(), autor_id=usuario.id)
    db.add(item)
    db.flush()
    log(db, usuario, 'criar_prontuario', item.id)
    db.commit()
    return {'id': item.id}

@router.get('/prontuarios')
def listar_prontuarios(db: Session = Depends(get_db), usuario=Depends(clinico)):
    itens = db.query(Prontuario).filter_by(autor_id=usuario.id).all()
    resultado = [serializar(i, 'id consulta_id anamnese diagnostico prescricao criado_em') for i in itens]
    for i in itens:
        log(db, usuario, 'ler_prontuario', i.id)
    db.commit()
    return resultado

def prontuario_proprio(db, id, usuario):
    item = obter(db, Prontuario, id)
    if item.autor_id != usuario.id:
        raise HTTPException(403, 'Acesso não autorizado.')
    return item

@router.post('/prontuarios/{id}/exames', status_code=201)
async def anexar_exame(id: int, arquivo: UploadFile = File(...), db: Session = Depends(get_db), usuario=Depends(clinico)):
    prontuario_proprio(db, id, usuario)
    conteudo = await arquivo.read(5 * 1024 * 1024 + 1)
    if len(conteudo) > 5 * 1024 * 1024 or not conteudo.startswith(b'%PDF-'):
        raise HTTPException(400, 'Envie um PDF de até 5 MB.')
    item = Exame(prontuario_id=id, nome=(arquivo.filename or 'exame.pdf')[:255], conteudo=conteudo)
    db.add(item)
    db.flush()
    log(db, usuario, 'anexar_exame', item.id)
    db.commit()
    return {'id': item.id}

@router.get('/prontuarios/{id}/exames')
def listar_exames(id: int, db: Session = Depends(get_db), usuario=Depends(clinico)):
    prontuario_proprio(db, id, usuario)
    return [serializar(i, 'id nome') for i in db.query(Exame).filter_by(prontuario_id=id).all()]

@router.get('/exames/{id}')
def baixar_exame(id: int, db: Session = Depends(get_db), usuario=Depends(clinico)):
    item = obter(db, Exame, id)
    prontuario_proprio(db, item.prontuario_id, usuario)
    conteudo = item.conteudo
    log(db, usuario, 'baixar_exame', id)
    db.commit()
    return Response(conteudo, media_type='application/pdf', headers={'Content-Disposition': 'attachment; filename="exame.pdf"', 'X-Content-Type-Options': 'nosniff'})

@router.post('/pagamentos', status_code=201)
def pagar(dados: Cobranca, db: Session = Depends(get_db), usuario=Depends(gestao)):
    consulta = obter(db, Consulta, dados.consulta_id)
    if consulta.status == 'cancelada':
        raise HTTPException(400, 'Consulta cancelada.')
    if db.query(Pagamento).filter_by(consulta_id=consulta.id).first():
        raise HTTPException(409, 'Pagamento já registrado.')
    item = Pagamento(**dados.model_dump())
    db.add(item)
    db.commit()
    return serializar(item, 'id consulta_id valor_centavos forma criado_em')

@router.get('/pagamentos')
def pagamentos(db: Session = Depends(get_db), usuario=Depends(gestao)):
    return [serializar(i, 'id consulta_id valor_centavos forma criado_em') for i in db.query(Pagamento).all()]

@router.get('/pagamentos/{id}/recibo')
def recibo(id: int, db: Session = Depends(get_db), usuario=Depends(gestao)):
    item = obter(db, Pagamento, id)
    return Response(f'Recibo acadêmico {id}\nConsulta: {item.consulta_id}\nValor: R$ {item.valor_centavos/100:.2f}\nForma: {item.forma}', media_type='text/plain')

@router.post('/usuarios', response_model=UsuarioResponse, status_code=201)
def criar_usuario(dados: UsuarioCreate, db: Session = Depends(get_db), usuario=Depends(admin)):
    email = dados.email.strip().lower()
    if db.query(Usuario).filter_by(email=email).first():
        raise HTTPException(409, 'E-mail já cadastrado.')
    item = Usuario(nome=dados.nome, email=email, perfil=dados.perfil, senha_hash=hash_senha(dados.senha), ativo=True)
    db.add(item)
    db.commit()
    return item

@router.get('/usuarios', response_model=list[UsuarioResponse])
def usuarios(db: Session = Depends(get_db), usuario=Depends(admin)):
    return db.query(Usuario).all()

@router.get('/auditoria')
def auditoria(db: Session = Depends(get_db), usuario=Depends(admin)):
    return [serializar(i, 'id usuario_id acao registro_id criado_em') for i in db.query(Auditoria).all()]
