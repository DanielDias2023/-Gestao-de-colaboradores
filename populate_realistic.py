import os
import django
import random
from datetime import datetime, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'projeto.settings')
django.setup()

from django.contrib.auth.models import User
from app.models import Colaborador, Documento, Treinamento, ExameCertificacao, EPI, Solicitacao
from django.utils import timezone

# Limpar dados existentes (exceto superuser)
print("Limpando dados antigos...")
Solicitacao.objects.all().delete()
Documento.objects.all().delete()
Treinamento.objects.all().delete()
ExameCertificacao.objects.all().delete()
EPI.objects.all().delete()
Colaborador.objects.all().delete()
User.objects.filter(is_superuser=False).delete()

print("Criando usuários e colaboradores...")

# Dados realistas
nomes_comuns = [
    ("Carlos Silva", "Operador de Máquinas"),
    ("Maria Santos", "Auxiliar de Produção"),
    ("João Oliveira", "Técnico de Manutenção"),
    ("Ana Costa", "Assistente Administrativo"),
    ("Pedro Souza", "Operador de Empilhadeira"),
    ("Juliana Lima", "Auxiliar de Almoxarifado"),
    ("Roberto Ferreira", "Técnico em Segurança"),
    ("Fernanda Alves", "Operadora de Produção"),
    ("Lucas Pereira", "Auxiliar de Limpeza"),
    ("Mariana Rocha", "Recepcionista"),
    ("Bruno Martins", "Motorista"),
    ("Camila Ribeiro", "Auxiliar Financeiro"),
]

nomes_gerentes = [
    ("Ricardo Mendes", "Gerente de Produção"),
    ("Patricia Gomes", "Gerente de RH"),
    ("Eduardo Santos", "Supervisor de Operações"),
]

# Criar usuários comuns
usuarios_comuns = []
colaboradores_comuns = []

for nome_completo, cargo in nomes_comuns:
    username = nome_completo.lower().replace(" ", ".")
    email = f"{username}@gmail.com"
    
    user = User.objects.create_user(
        username=username,
        email=email,
        password='admin',
        is_staff=False,
        is_superuser=False
    )
    
    data_admissao = datetime.now().date() - timedelta(days=random.randint(30, 1095))
    
    colaborador = Colaborador.objects.create(
        nome=nome_completo,
        cargo=cargo,
        data_admissao=data_admissao,
        user=user
    )
    
    usuarios_comuns.append(user)
    colaboradores_comuns.append(colaborador)
    print(f"✓ Usuário comum: {username} / admin")

# Criar gerentes/admins
usuarios_gerentes = []
colaboradores_gerentes = []

for nome_completo, cargo in nomes_gerentes:
    username = nome_completo.lower().replace(" ", ".")
    email = f"{username}@gmail.com"
    
    user = User.objects.create_user(
        username=username,
        email=email,
        password='admin',
        is_staff=True,
        is_superuser=False
    )
    
    data_admissao = datetime.now().date() - timedelta(days=random.randint(365, 2555))
    
    colaborador = Colaborador.objects.create(
        nome=nome_completo,
        cargo=cargo,
        data_admissao=data_admissao,
        user=user
    )
    
    usuarios_gerentes.append(user)
    colaboradores_gerentes.append(colaborador)
    print(f"✓ Gerente: {username} / admin (STAFF)")

print("\nCriando documentos com imagens...")

# URLs de imagens realistas relacionadas a documentos corporativos
imagens_documentos = [
    "https://images.unsplash.com/photo-1554224311-beee4ece0a04?w=800",  # Documentos
    "https://images.unsplash.com/photo-1450101499163-c8848c66ca85?w=800",  # Contrato
    "https://images.unsplash.com/photo-1507925921958-8a62f3d1a50d?w=800",  # Certificado
    "https://images.unsplash.com/photo-1586281380349-632531db7ed4?w=800",  # Formulário
    "https://images.unsplash.com/photo-1568992687947-868a62a9f521?w=800",  # Clipboard
    "https://images.unsplash.com/photo-1521587760476-6c12a4b040da?w=800",  # Escritório
    "https://images.unsplash.com/photo-1434030216411-0b793f4b4173?w=800",  # Nota
    "https://images.unsplash.com/photo-1586281380117-5a60ae2050cc?w=800",  # Documento assinado
]

tipos_documentos = [
    "Contrato de Trabalho",
    "ASO - Atestado de Saúde Ocupacional",
    "Certificado de Treinamento",
    "Ficha de EPI",
    "Termo de Responsabilidade",
    "Declaração",
    "Comprovante de Entrega",
    "Avaliação de Desempenho",
]

todos_colaboradores = colaboradores_comuns + colaboradores_gerentes

for i in range(35):
    colaborador = random.choice(todos_colaboradores)
    tipo = random.choice(tipos_documentos)
    img_url = random.choice(imagens_documentos)
    
    dias_atras = random.randint(1, 365)
    data_emissao = datetime.now().date() - timedelta(days=dias_atras)
    
    # Alguns documentos têm vencimento
    data_vencimento = None
    if random.random() > 0.4:
        data_vencimento = data_emissao + timedelta(days=random.randint(180, 730))
    
    Documento.objects.create(
        colaborador=colaborador,
        titulo=f"{tipo} - {colaborador.nome}",
        arquivo=img_url,  # Usando URL da imagem
        tipo=tipo,
        descricao=f"Documento {tipo.lower()} referente ao colaborador {colaborador.nome}",
        data_emissao=data_emissao,
        data_vencimento=data_vencimento
    )

print(f"✓ {Documento.objects.count()} documentos criados")

print("\nCriando treinamentos...")

treinamentos_tipos = [
    "NR-10 - Segurança em Instalações Elétricas",
    "NR-35 - Trabalho em Altura",
    "NR-12 - Segurança em Máquinas",
    "Primeiros Socorros",
    "Combate a Incêndio",
    "Direção Defensiva",
    "Operação de Empilhadeira",
    "Integração de Novos Colaboradores",
]

for i in range(28):
    colaborador = random.choice(todos_colaboradores)
    nome_treinamento = random.choice(treinamentos_tipos)
    dias_atras = random.randint(5, 300)
    data_realizacao = datetime.now().date() - timedelta(days=dias_atras)
    status = random.choice(['Concluído', 'Concluído', 'Concluído', 'Pendente'])
    
    Treinamento.objects.create(
        colaborador=colaborador,
        nome_treinamento=nome_treinamento,
        data_realizacao=data_realizacao,
        status=status
    )

print(f"✓ {Treinamento.objects.count()} treinamentos criados")

print("\nCriando exames e certificações...")

tipos_exames = [
    "ASO Admissional",
    "ASO Periódico",
    "ASO Demissional",
    "Exame Toxicológico",
    "Audiometria",
    "Acuidade Visual",
    "Espirometria",
]

for i in range(25):
    colaborador = random.choice(todos_colaboradores)
    tipo = random.choice(tipos_exames)
    dias_atras = random.randint(10, 400)
    data_realizacao = datetime.now().date() - timedelta(days=dias_atras)
    data_vencimento = data_realizacao + timedelta(days=random.randint(180, 365))
    
    ExameCertificacao.objects.create(
        colaborador=colaborador,
        tipo=tipo,
        data_realizacao=data_realizacao,
        data_vencimento=data_vencimento
    )

print(f"✓ {ExameCertificacao.objects.count()} exames criados")

print("\nCriando EPIs...")

tipos_epi = [
    "Capacete de Segurança",
    "Óculos de Proteção",
    "Protetor Auricular",
    "Luvas de Segurança",
    "Botas de Segurança",
    "Máscara Respiratória",
    "Cinto de Segurança",
    "Vestimenta de Proteção",
]

for i in range(40):
    colaborador = random.choice(todos_colaboradores)
    nome_epi = random.choice(tipos_epi)
    dias_atras = random.randint(5, 200)
    data_entrega = datetime.now().date() - timedelta(days=dias_atras)
    validade = data_entrega + timedelta(days=random.randint(180, 540))
    
    EPI.objects.create(
        colaborador=colaborador,
        nome_epi=nome_epi,
        data_entrega=data_entrega,
        validade=validade
    )

print(f"✓ {EPI.objects.count()} EPIs criados")

print("\nCriando solicitações (pendentes, aprovadas e rejeitadas)...")

# Solicitações pendentes (usuários comuns solicitando)
for i in range(8):
    solicitante = random.choice(usuarios_comuns)
    colaborador = random.choice(todos_colaboradores)
    tipo = random.choice(['treinamento', 'exame', 'epi'])
    
    solicitacao = Solicitacao.objects.create(
        tipo=tipo,
        colaborador=colaborador,
        solicitante=solicitante,
        status='pendente',
        observacoes=f"Solicitação de {tipo} para {colaborador.nome}"
    )
    
    if tipo == 'treinamento':
        solicitacao.nome_treinamento = random.choice(treinamentos_tipos)
        solicitacao.data_realizacao_treinamento = datetime.now().date() + timedelta(days=random.randint(5, 30))
    elif tipo == 'exame':
        solicitacao.tipo_exame = random.choice(tipos_exames)
        solicitacao.data_realizacao_exame = datetime.now().date() + timedelta(days=random.randint(5, 20))
        solicitacao.data_vencimento_exame = solicitacao.data_realizacao_exame + timedelta(days=365)
    elif tipo == 'epi':
        solicitacao.nome_epi = random.choice(tipos_epi)
        solicitacao.data_entrega_epi = datetime.now().date() + timedelta(days=random.randint(2, 10))
        solicitacao.validade_epi = solicitacao.data_entrega_epi + timedelta(days=365)
    
    solicitacao.save()

# Solicitações aprovadas (aprovadas por gerentes)
for i in range(12):
    solicitante = random.choice(usuarios_comuns)
    colaborador = random.choice(todos_colaboradores)
    aprovador = random.choice(usuarios_gerentes)
    tipo = random.choice(['treinamento', 'exame', 'epi'])
    
    dias_atras = random.randint(2, 30)
    
    solicitacao = Solicitacao.objects.create(
        tipo=tipo,
        colaborador=colaborador,
        solicitante=solicitante,
        status='aprovada',
        aprovador=aprovador,
        observacoes=f"Solicitação aprovada de {tipo}",
        data_resposta=timezone.now() - timedelta(days=dias_atras)
    )
    
    if tipo == 'treinamento':
        solicitacao.nome_treinamento = random.choice(treinamentos_tipos)
        solicitacao.data_realizacao_treinamento = datetime.now().date() - timedelta(days=dias_atras)
    elif tipo == 'exame':
        solicitacao.tipo_exame = random.choice(tipos_exames)
        solicitacao.data_realizacao_exame = datetime.now().date() - timedelta(days=dias_atras)
        solicitacao.data_vencimento_exame = solicitacao.data_realizacao_exame + timedelta(days=365)
    elif tipo == 'epi':
        solicitacao.nome_epi = random.choice(tipos_epi)
        solicitacao.data_entrega_epi = datetime.now().date() - timedelta(days=dias_atras)
        solicitacao.validade_epi = solicitacao.data_entrega_epi + timedelta(days=365)
    
    solicitacao.save()

# Solicitações rejeitadas (rejeitadas por gerentes)
justificativas = [
    "Colaborador já possui treinamento válido",
    "Exame não está no cronograma deste mês",
    "EPI já foi entregue recentemente",
    "Solicitação duplicada",
    "Fora do prazo regulamentar",
]

for i in range(5):
    solicitante = random.choice(usuarios_comuns)
    colaborador = random.choice(todos_colaboradores)
    aprovador = random.choice(usuarios_gerentes)
    tipo = random.choice(['treinamento', 'exame', 'epi'])
    
    dias_atras = random.randint(1, 20)
    
    solicitacao = Solicitacao.objects.create(
        tipo=tipo,
        colaborador=colaborador,
        solicitante=solicitante,
        status='rejeitada',
        aprovador=aprovador,
        justificativa_rejeicao=random.choice(justificativas),
        observacoes=f"Solicitação de {tipo}",
        data_resposta=timezone.now() - timedelta(days=dias_atras)
    )
    
    if tipo == 'treinamento':
        solicitacao.nome_treinamento = random.choice(treinamentos_tipos)
    elif tipo == 'exame':
        solicitacao.tipo_exame = random.choice(tipos_exames)
    elif tipo == 'epi':
        solicitacao.nome_epi = random.choice(tipos_epi)
    
    solicitacao.save()

print(f"✓ {Solicitacao.objects.count()} solicitações criadas")
print(f"  - Pendentes: {Solicitacao.objects.filter(status='pendente').count()}")
print(f"  - Aprovadas: {Solicitacao.objects.filter(status='aprovada').count()}")
print(f"  - Rejeitadas: {Solicitacao.objects.filter(status='rejeitada').count()}")

print("\n" + "="*60)
print("POPULAÇÃO CONCLUÍDA!")
print("="*60)
print("\n📊 RESUMO:")
print(f"  • {User.objects.filter(is_superuser=False).count()} usuários criados")
print(f"    - {User.objects.filter(is_staff=True, is_superuser=False).count()} gerentes (is_staff=True)")
print(f"    - {User.objects.filter(is_staff=False).count()} usuários comuns")
print(f"  • {Colaborador.objects.count()} colaboradores")
print(f"  • {Documento.objects.count()} documentos (com imagens)")
print(f"  • {Treinamento.objects.count()} treinamentos")
print(f"  • {ExameCertificacao.objects.count()} exames")
print(f"  • {EPI.objects.count()} EPIs")
print(f"  • {Solicitacao.objects.count()} solicitações")

print("\n🔑 CREDENCIAIS:")
print("\nGERENTES (is_staff=True):")
for nome, cargo in nomes_gerentes:
    username = nome.lower().replace(" ", ".")
    print(f"  • {username} / admin - {cargo}")

print("\nUSUÁRIOS COMUNS:")
for nome, cargo in nomes_comuns[:3]:
    username = nome.lower().replace(" ", ".")
    print(f"  • {username} / admin - {cargo}")
print(f"  • ... e mais {len(nomes_comuns)-3} usuários comuns")

print("\n💡 Todos os usuários usam a senha: admin")
print("   Formato de email: nomeDoUsuario@gmail.com")
print("\n✅ Banco de dados populado com sucesso!")
