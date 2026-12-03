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
Interface e API: login, dashboard, cadastro e edição de pacientes, cadastro de médicos/especialidades, agendamento, reagendamento/cancelamento, usuários, prontuários com prescrição, exames PDF (até 5 MB), pagamentos, recibo textual e auditoria básica. Prontuários são acessíveis ao médico autor. Cadastre usuário médico via /usuarios e autentique-se com ele para testar.

## Testes
`python -m pytest backend/tests -q`

## Limitações
Protótipo local, não destinado à produção. Interface com menus por perfil; o perfil paciente ainda não possui portal individual. Não há vínculo entre conta médica e cadastro de médico, nem portal do paciente. Conflitos verificam início igual, não duração/disponibilidade. Auditoria sem edição pela API, mas não imutável contra acesso ao banco. Não há comprovação de LGPD, disponibilidade ou desempenho. Bootstrap inicial deve ser desabilitado/protegido antes de exposição pública. Não publique banco, senhas ou arquivos de pacientes. A chave aleatória padrão muda ao reiniciar; configure SECRET_KEY no ambiente.

## MedCore — atualização visual

Interface com tema claro/escuro, menu compacto e identidade verde-petróleo. Consultas têm duração presumida de 30 minutos para verificação de sobreposição. Não há ainda garantia de concorrência, agenda individual ou portal do paciente. Use somente dados fictícios. Execute `python -m pytest backend/tests -v` após instalar as dependências.
