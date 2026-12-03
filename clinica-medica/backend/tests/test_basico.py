from backend.app.security.auth import hash_senha, verificar_senha, criar_token
from backend.app.schemas.consulta import ConsultaCreate
from pydantic import ValidationError
import pytest
import jwt
from backend.app.security.auth import SECRET_KEY, ALGORITHM

def test_senha():
    hash_ = hash_senha('Teste123456')
    assert verificar_senha('Teste123456', hash_)
    assert not verificar_senha('errada', hash_)

def test_token():
    assert jwt.decode(criar_token({'sub':'1'}), SECRET_KEY, algorithms=[ALGORITHM])['sub'] == '1'

def test_consulta_invalida():
    with pytest.raises(ValidationError):
        ConsultaCreate(paciente_id=0, medico_id=1, data_hora='2030-01-01T09:00:00')
