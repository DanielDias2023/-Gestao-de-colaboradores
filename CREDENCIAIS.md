# 🔐 CREDENCIAIS E INFORMAÇÕES DO SISTEMA

## 📊 Banco de Dados Populado

O sistema foi populado com dados realistas incluindo:
- **15 usuários** (12 comuns + 3 gerentes)
- **35 documentos** com imagens do Unsplash
- **28 treinamentos**
- **25 exames e certificações**
- **40 EPIs**
- **25 solicitações** (8 pendentes, 12 aprovadas, 5 rejeitadas)

---

## 👥 CREDENCIAIS DE ACESSO

### 🔑 GERENTES (is_staff=True - Podem aprovar solicitações)

| Usuário | Senha | Email | Cargo |
|---------|-------|-------|-------|
| ricardo.mendes | admin | ricardo.mendes@gmail.com | Gerente de Produção |
| patricia.gomes | admin | patricia.gomes@gmail.com | Gerente de RH |
| eduardo.santos | admin | eduardo.santos@gmail.com | Supervisor de Operações |

### 👤 USUÁRIOS COMUNS (Podem criar solicitações)

| Usuário | Senha | Email | Cargo |
|---------|-------|-------|-------|
| carlos.silva | admin | carlos.silva@gmail.com | Operador de Máquinas |
| maria.santos | admin | maria.santos@gmail.com | Auxiliar de Produção |
| joão.oliveira | admin | joão.oliveira@gmail.com | Técnico de Manutenção |
| ana.costa | admin | ana.costa@gmail.com | Assistente Administrativo |
| pedro.souza | admin | pedro.souza@gmail.com | Operador de Empilhadeira |
| juliana.lima | admin | juliana.lima@gmail.com | Auxiliar de Almoxarifado |
| roberto.ferreira | admin | roberto.ferreira@gmail.com | Técnico em Segurança |
| fernanda.alves | admin | fernanda.alves@gmail.com | Operadora de Produção |
| lucas.pereira | admin | lucas.pereira@gmail.com | Auxiliar de Limpeza |
| mariana.rocha | admin | mariana.rocha@gmail.com | Recepcionista |
| bruno.martins | admin | bruno.martins@gmail.com | Motorista |
| camila.ribeiro | admin | camila.ribeiro@gmail.com | Auxiliar Financeiro |

---

## 🚀 COMO USAR

### 1️⃣ Aplicar Migrations (se necessário)
```bash
cd /home/pedro/Documents/gestao_colaboradores
python3 manage.py migrate
```

### 2️⃣ Popular o Banco de Dados
```bash
python3 populate_realistic.py
```

### 3️⃣ Iniciar o Servidor
```bash
python3 manage.py runserver 0.0.0.0:8000
```

### 4️⃣ Acessar o Sistema
Abra o navegador em: `http://localhost:8000`

---

## 🎯 FUNCIONALIDADES POR TIPO DE USUÁRIO

### GERENTES (is_staff=True):
- ✅ Ver e criar colaboradores
- ✅ Gerenciar credenciais de login
- ✅ Ver todas as solicitações
- ✅ Aprovar solicitações (cria automaticamente o registro)
- ✅ Rejeitar solicitações (com justificativa)
- ✅ Acesso completo a todas as seções

### USUÁRIOS COMUNS:
- ✅ Ver colaboradores, documentos, treinamentos, exames, EPIs
- ✅ Criar solicitações de treinamento, exame ou EPI
- ✅ Ver suas próprias solicitações e status
- ✅ Ver justificativas de rejeição
- ❌ Não podem criar diretamente (apenas solicitar)
- ❌ Não podem cadastrar colaboradores

---

## 📸 IMAGENS DOS DOCUMENTOS

Os documentos foram populados com imagens do Unsplash relacionadas a:
- Documentos corporativos
- Contratos
- Certificados
- Formulários
- Clipboard
- Escritório

URLs usadas (exemplos):
- https://images.unsplash.com/photo-1554224311-beee4ece0a04?w=800
- https://images.unsplash.com/photo-1450101499163-c8848c66ca85?w=800
- https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?w=800

---

## 🔄 FLUXO DE SOLICITAÇÕES

1. **Usuário comum** acessa "Minhas Solicitações"
2. Clica em "Nova Solicitação"
3. Seleciona tipo (Treinamento, Exame ou EPI)
4. Preenche dados específicos do tipo
5. Envia solicitação (status: **pendente**)
6. **Gerente** vê na seção "Aprovar Solicitações"
7. Pode:
   - **Aprovar**: Cria o registro automaticamente
   - **Rejeitar**: Informa justificativa
8. Usuário vê status atualizado

---

## 📋 SOLICITAÇÕES CRIADAS

- **8 pendentes**: Aguardando aprovação de gerentes
- **12 aprovadas**: Já processadas e registros criados
- **5 rejeitadas**: Com justificativas de rejeição

---

## 🎨 MELHORIAS IMPLEMENTADAS

✅ Sistema de permissões por tipo de usuário
✅ Navbar condicional (gerentes vs comuns)
✅ Preview de imagens nos documentos
✅ Badges de status coloridos
✅ Alertas de documentos vencidos
✅ Mensagens de feedback (success/warning)
✅ Formulário dinâmico por tipo de solicitação
✅ Filtros por status (pendente/aprovada/rejeitada)
✅ Dashboard com contador de solicitações pendentes

---

## 💾 ARQUIVOS CRIADOS

- `populate_realistic.py` - Script de população com dados realistas
- `run_migrate.py` - Script auxiliar para migrations
- `CREDENCIAIS.md` - Este arquivo

---

## ⚠️ OBSERVAÇÕES

- Todos os usuários usam a senha: **admin**
- Emails no formato: **nomeDoUsuario@gmail.com**
- O superuser 'admin' original não foi alterado
- Documentos antigos foram limpos na população

---

**Sistema pronto para uso! 🎉**
