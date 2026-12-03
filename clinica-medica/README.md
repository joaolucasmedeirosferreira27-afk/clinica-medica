# Sistema de Gestão para Clínica Médica
Protótipo acadêmico em FastAPI, SQLite e JavaScript. Utilize exclusivamente dados fictícios.

## Executar (Windows / PowerShell)
Na raiz do projeto:
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r backend/requirements.txt
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_urlsafe(48))")
python -m uvicorn backend.app.main:app --reload
```
Interface: http://127.0.0.1:8000/app — API: http://127.0.0.1:8000/docs.
No primeiro uso, cadastre um administrador em POST /auth/bootstrap-admin (somente banco vazio). Escolha senha própria. Use Authorize no Swagger. Cadastre especialidades e médicos antes de agendar.

## Módulos
Interface: login, dashboard, pacientes, médicos (consulta) e agendamento. API: edição de pacientes, cadastro de médicos/especialidades, reagendamento/cancelamento, usuários, prontuários com prescrição, exames PDF (até 5 MB), pagamentos, recibo textual e auditoria básica. Prontuários são acessíveis ao médico autor. Cadastre usuário médico via /usuarios e autentique-se com ele para testar.

## Testes
`python -m pytest backend/tests -q`

## Limitações
Protótipo local, não destinado à produção. Módulos adicionais disponíveis no Swagger, ainda sem formulários dedicados. Não há vínculo entre conta médica e cadastro de médico, nem portal do paciente. Conflitos verificam início igual, não duração/disponibilidade. Auditoria sem edição pela API, mas não imutável contra acesso ao banco. Não há comprovação de LGPD, disponibilidade ou desempenho. Bootstrap inicial deve ser desabilitado/protegido antes de exposição pública. Não publique banco, senhas ou arquivos de pacientes. A chave aleatória padrão muda ao reiniciar; configure SECRET_KEY no ambiente.
