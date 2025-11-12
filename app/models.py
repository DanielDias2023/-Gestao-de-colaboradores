from django.db import models
from django.contrib.auth.models import User

class Colaborador(models.Model):
    nome = models.CharField(max_length=100)
    cargo = models.CharField(max_length=50)
    data_admissao = models.DateField()
    # Opcional para manter colaboradores existentes sem usuário
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='colaborador')

    def __str__(self):
        return self.nome

class Documento(models.Model):
    TIPO_CHOICES = [
        ('ASO - Atestado de Saúde Ocupacional', 'ASO - Atestado de Saúde Ocupacional'),
        ('Avaliação de Desempenho', 'Avaliação de Desempenho'),
        ('Certificado de Treinamento', 'Certificado de Treinamento'),
        ('Contrato de Trabalho', 'Contrato de Trabalho'),
        ('Declaração', 'Declaração'),
        ('Exame Admissional', 'Exame Admissional'),
        ('Exame Periódico', 'Exame Periódico'),
        ('Exame Demissional', 'Exame Demissional'),
        ('Termo de Rescisão', 'Termo de Rescisão'),
        ('Outros', 'Outros'),
    ]
    
    colaborador = models.ForeignKey(Colaborador, on_delete=models.CASCADE)
    titulo = models.CharField(max_length=200, blank=True)
    arquivo = models.CharField(max_length=500, null=True, blank=True)  # Aceita URL ou caminho
    arquivo_upload = models.FileField(upload_to='documentos/', null=True, blank=True)
    tipo = models.CharField(max_length=50, blank=True, choices=TIPO_CHOICES)
    descricao = models.TextField(null=True, blank=True)
    data_emissao = models.DateField(null=True, blank=True)
    data_vencimento = models.DateField(null=True, blank=True, db_index=True)
    criado_em = models.DateTimeField(auto_now_add=True, null=True, db_index=True)

    def __str__(self):
        return f"{self.tipo} - {self.colaborador.nome}"
    
    @property
    def is_url(self):
        """True se arquivo armazenado for uma URL completa"""
        return bool(self.arquivo and (self.arquivo.startswith('http://') or self.arquivo.startswith('https://')))

    @property
    def arquivo_url(self):
        """URL a ser usada no preview/abertura, priorizando arquivo enviado."""
        if self.arquivo_upload:
            try:
                return self.arquivo_upload.url
            except Exception:
                return ''
        return self.arquivo or ''

class Treinamento(models.Model):
    STATUS_CHOICES = [
        ('Concluído', 'Concluído'),
        ('Pendente', 'Pendente'),
    ]
    colaborador = models.ForeignKey(Colaborador, on_delete=models.CASCADE)
    nome_treinamento = models.CharField(max_length=100)
    data_realizacao = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, db_index=True)

    def __str__(self):
        return f"{self.nome_treinamento} - {self.colaborador.nome}"

class ExameCertificacao(models.Model):
    colaborador = models.ForeignKey(Colaborador, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=100)
    data_realizacao = models.DateField()
    data_vencimento = models.DateField(db_index=True)

    def __str__(self):
        return f"{self.tipo} - {self.colaborador.nome}"

class EPI(models.Model):
    colaborador = models.ForeignKey(Colaborador, on_delete=models.CASCADE)
    nome_epi = models.CharField(max_length=100)
    data_entrega = models.DateField()
    validade = models.DateField(db_index=True)

    def __str__(self):
        return f"{self.nome_epi} - {self.colaborador.nome}"


class Solicitacao(models.Model):
    TIPO_CHOICES = [
        ('treinamento', 'Treinamento'),
        ('exame', 'Exame/Certificação'),
        ('epi', 'EPI'),
    ]
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('aprovada', 'Aprovada'),
        ('rejeitada', 'Rejeitada'),
    ]
    
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    colaborador = models.ForeignKey(Colaborador, on_delete=models.CASCADE, related_name='solicitacoes')
    solicitante = models.ForeignKey(User, on_delete=models.CASCADE, related_name='solicitacoes_criadas')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pendente', db_index=True)
    data_solicitacao = models.DateTimeField(auto_now_add=True, db_index=True)
    data_resposta = models.DateTimeField(null=True, blank=True)
    aprovador = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='solicitacoes_aprovadas')
    justificativa_rejeicao = models.TextField(blank=True)
    
    # Campos específicos para cada tipo
    # Treinamento
    nome_treinamento = models.CharField(max_length=100, blank=True)
    data_realizacao_treinamento = models.DateField(null=True, blank=True)
    
    # Exame
    tipo_exame = models.CharField(max_length=100, blank=True)
    data_realizacao_exame = models.DateField(null=True, blank=True)
    data_vencimento_exame = models.DateField(null=True, blank=True)
    
    # EPI
    nome_epi = models.CharField(max_length=100, blank=True)
    data_entrega_epi = models.DateField(null=True, blank=True)
    validade_epi = models.DateField(null=True, blank=True)
    
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ['-data_solicitacao']

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.colaborador.nome} ({self.get_status_display()})"
