from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db import transaction
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from .models import Colaborador, Documento, Treinamento, ExameCertificacao, EPI, Solicitacao
from .forms import ColaboradorForm, DocumentoForm, ColaboradorUserCreateForm, ColaboradorLoginUpdateForm, UserCreateForColaboradorForm
from .forms import EPIForm
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash

def is_staff_user(user):
    return user.is_staff or user.is_superuser

@login_required
def lista_colaboradores(request):
    colaboradores = Colaborador.objects.all()
    return render(request, 'colaboradores.html', {'colaboradores': colaboradores})

@login_required
@user_passes_test(is_staff_user)
def novo_colaborador(request):
    """Cria um colaborador junto com o usuário de acesso."""
    if request.method == 'POST':
        form = ColaboradorUserCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                colaborador = form.save()
            messages.success(request, f"Colaborador '{colaborador.nome}' criado com usuário '{colaborador.user.username}'.")
            return redirect('lista_colaboradores')
    else:
        form = ColaboradorUserCreateForm()
    return render(request, 'colaboradores/novo.html', {'form': form})

@login_required
@user_passes_test(is_staff_user)
def editar_login_colaborador(request, pk):
    colaborador = get_object_or_404(Colaborador, pk=pk)
    creating = colaborador.user is None
    if request.method == 'POST':
        if creating:
            form = UserCreateForColaboradorForm(request.POST)
            if form.is_valid():
                with transaction.atomic():
                    user = form.create_user()
                    colaborador.user = user
                    colaborador.save()
                messages.success(request, 'Usuário criado e vinculado ao colaborador.')
                return redirect('lista_colaboradores')
        else:
            form = ColaboradorLoginUpdateForm(request.POST, user=colaborador.user)
            if form.is_valid():
                form.save()
                # Se alterou a senha do usuário logado, manter sessão
                if request.user == colaborador.user and form.cleaned_data.get('password1'):
                    update_session_auth_hash(request, colaborador.user)
                messages.success(request, 'Dados de login atualizados com sucesso.')
                return redirect('lista_colaboradores')
    else:
        form = UserCreateForColaboradorForm() if creating else ColaboradorLoginUpdateForm(user=colaborador.user)
    return render(request, 'colaboradores/editar_login.html', {'form': form, 'colaborador': colaborador, 'creating': creating})


@login_required
def lista_documentos(request):
    hoje = timezone.now().date()
    # Staff vê todos os documentos; usuários comuns veem apenas os seus
    if is_staff_user(request.user):
        documentos = Documento.objects.order_by('-criado_em').all()
    else:
        # Usuário comum vê apenas documentos do seu colaborador vinculado
        try:
            colaborador = request.user.colaborador
            documentos = Documento.objects.filter(colaborador=colaborador).order_by('-criado_em')
        except Colaborador.DoesNotExist:
            documentos = Documento.objects.none()
    return render(request, 'documentos.html', {'documentos': documentos, 'hoje': hoje})

@login_required
def lista_treinamentos(request):
    hoje = timezone.now().date()
    treinamentos = Treinamento.objects.all()
    return render(request, 'treinamentos.html', {'treinamentos': treinamentos, 'hoje': hoje})

@login_required
def lista_exames(request):
    hoje = timezone.now().date()
    exames = ExameCertificacao.objects.all()
    return render(request, 'exames_certificacoes.html', {'exames': exames, 'hoje': hoje})

@login_required
def lista_epis(request):
    hoje = timezone.now().date()
    if request.method == 'POST':
        # Permite criação direta por staff
        if not is_staff_user(request.user):
            raise PermissionDenied
        colaborador_id = request.POST.get('colaborador')
        nome_epi = request.POST.get('nome_epi', '').strip()
        data_entrega = request.POST.get('data_entrega') or None
        validade = request.POST.get('validade') or None
        if colaborador_id and nome_epi and data_entrega and validade:
            colaborador = get_object_or_404(Colaborador, pk=colaborador_id)
            EPI.objects.create(
                colaborador=colaborador,
                nome_epi=nome_epi,
                data_entrega=data_entrega,
                validade=validade
            )
            messages.success(request, 'EPI cadastrado com sucesso.')
            return redirect('lista_epis')
        else:
            messages.error(request, 'Preencha todos os campos para cadastrar o EPI.')

    epis = EPI.objects.select_related('colaborador').all()
    context = {'epis': epis, 'hoje': hoje}
    if is_staff_user(request.user):
        context['colaboradores'] = Colaborador.objects.all()
    return render(request, 'epis.html', context)

@login_required
def dashboard(request):
    hoje = timezone.now().date()
    is_staff = is_staff_user(request.user)
    
    if is_staff:
        # Staff vê estatísticas globais
        documentos = Documento.objects.order_by('-criado_em').all()
        documentos_vencidos = Documento.objects.filter(
            data_vencimento__isnull=False,
            data_vencimento__lt=hoje
        ).count()
        epis_a_vencer = EPI.objects.filter(
            validade__isnull=False,
            validade__lte=hoje + timezone.timedelta(days=30)
        ).count()
        treinamentos_pendentes = Treinamento.objects.filter(status='Pendente').count()
        total_colaboradores = Colaborador.objects.count()
        solicitacoes_pendentes = Solicitacao.objects.filter(status='pendente').count()
    else:
        # Usuário comum vê apenas suas próprias estatísticas
        try:
            colaborador = request.user.colaborador
            documentos = Documento.objects.filter(colaborador=colaborador).order_by('-criado_em')
            documentos_vencidos = Documento.objects.filter(
                colaborador=colaborador,
                data_vencimento__isnull=False,
                data_vencimento__lt=hoje
            ).count()
            epis_a_vencer = EPI.objects.filter(
                colaborador=colaborador,
                validade__isnull=False,
                validade__lte=hoje + timezone.timedelta(days=30)
            ).count()
            treinamentos_pendentes = Treinamento.objects.filter(
                colaborador=colaborador,
                status='Pendente'
            ).count()
            total_colaboradores = 1
            solicitacoes_pendentes = Solicitacao.objects.filter(
                solicitante=request.user,
                status='pendente'
            ).count()
        except Colaborador.DoesNotExist:
            documentos = Documento.objects.none()
            documentos_vencidos = 0
            epis_a_vencer = 0
            treinamentos_pendentes = 0
            total_colaboradores = 0
            solicitacoes_pendentes = 0
    
    context = {
        'total_colaboradores': total_colaboradores,
        'documentos_vencidos': documentos_vencidos,
        'treinamentos_pendentes': treinamentos_pendentes,
        'epis_vencer': epis_a_vencer,
        'documentos': documentos[:10],
        'solicitacoes_pendentes': solicitacoes_pendentes,
        'is_staff': is_staff,
    }
    return render(request, 'dashboard.html', context)

@login_required
@user_passes_test(is_staff_user)
def editar_epi(request, pk):
    epi = get_object_or_404(EPI, pk=pk)
    if request.method == 'POST':
        form = EPIForm(request.POST, instance=epi)
        if form.is_valid():
            form.save()
            messages.success(request, 'EPI atualizado com sucesso.')
            return redirect('lista_epis')
    else:
        form = EPIForm(instance=epi)
    return render(request, 'epis/editar.html', {'form': form, 'epi': epi})


@login_required
def upload(request):
    """Upload view: salva arquivo OU URL criando Documento."""
    if request.method == 'POST':
        form = DocumentoForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            doc: Documento = form.save(commit=False)
            # Precedência: se arquivo_upload presente, ignorar URL vazia/fornecida
            if form.cleaned_data.get('arquivo_upload'):
                doc.arquivo_upload = form.cleaned_data['arquivo_upload']
            else:
                doc.arquivo = form.cleaned_data.get('arquivo')
            doc.save()
            messages.success(request, 'Documento cadastrado com sucesso.')
            return redirect('lista_documentos')
        else:
            messages.error(request, 'Verifique os erros do formulário.')
    else:
        form = DocumentoForm(user=request.user)
    return render(request, 'upload.html', {'form': form})




@login_required
def excluir_documento(request, pk):
    """Permite excluir documento: próprio usuário ou staff."""
    doc = get_object_or_404(Documento, pk=pk)
    
    # Verificar permissão: próprio colaborador ou staff
    is_owner = False
    if hasattr(request.user, 'colaborador'):
        is_owner = doc.colaborador == request.user.colaborador
    
    if not (is_owner or is_staff_user(request.user)):
        messages.error(request, 'Você não tem permissão para excluir este documento.')
        return redirect('lista_documentos')
    
    if request.method == 'POST':
        titulo = doc.titulo
        doc.delete()
        messages.success(request, f'Documento "{titulo}" excluído com sucesso.')
        return redirect('lista_documentos')
    
    return render(request, 'documentos/excluir.html', {'documento': doc})


# ===== VIEWS DE SOLICITAÇÃO (usuários comuns) =====

@login_required
def nova_solicitacao(request):
    """Permite usuário comum solicitar treinamento, exame ou EPI."""
    # Tentar obter colaborador vinculado ao usuário logado
    try:
        colaborador_logado = request.user.colaborador
    except Colaborador.DoesNotExist:
        messages.error(request, 'Você não tem um perfil de colaborador vinculado. Entre em contato com a administração.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        tipo = request.POST.get('tipo')
        observacoes = request.POST.get('observacoes', '')
        
        # Sempre usar o colaborador do usuário logado (não aceita do POST)
        colaborador = colaborador_logado
        
        solicitacao = Solicitacao.objects.create(
            tipo=tipo,
            colaborador=colaborador,
            solicitante=request.user,
            observacoes=observacoes
        )
        
        # Campos específicos por tipo
        if tipo == 'treinamento':
            solicitacao.nome_treinamento = request.POST.get('nome_treinamento', '')
            solicitacao.data_realizacao_treinamento = request.POST.get('data_realizacao_treinamento') or None
        elif tipo == 'exame':
            solicitacao.tipo_exame = request.POST.get('tipo_exame', '')
            solicitacao.data_realizacao_exame = request.POST.get('data_realizacao_exame') or None
            solicitacao.data_vencimento_exame = request.POST.get('data_vencimento_exame') or None
        elif tipo == 'epi':
            solicitacao.nome_epi = request.POST.get('nome_epi', '')
            solicitacao.data_entrega_epi = request.POST.get('data_entrega_epi') or None
            solicitacao.validade_epi = request.POST.get('validade_epi') or None
        
        solicitacao.save()
        messages.success(request, 'Solicitação enviada com sucesso! Aguarde aprovação.')
        return redirect('minhas_solicitacoes')
    
    # Passar o colaborador logado para o template
    return render(request, 'solicitacoes/nova.html', {'colaborador_logado': colaborador_logado})


@login_required
def minhas_solicitacoes(request):
    """Lista solicitações do usuário logado."""
    solicitacoes = Solicitacao.objects.filter(solicitante=request.user).select_related('colaborador', 'aprovador')
    return render(request, 'solicitacoes/minhas.html', {'solicitacoes': solicitacoes})


# ===== VIEWS DE APROVAÇÃO (apenas staff) =====

@login_required
@user_passes_test(is_staff_user)
def lista_solicitacoes(request):
    """Lista todas as solicitações pendentes para aprovação."""
    status_filtro = request.GET.get('status', 'pendente')
    solicitacoes = Solicitacao.objects.filter(status=status_filtro)
    return render(request, 'solicitacoes/lista.html', {
        'solicitacoes': solicitacoes,
        'status_filtro': status_filtro
    })


@login_required
@user_passes_test(is_staff_user)
def aprovar_solicitacao(request, pk):
    """Aprova uma solicitação e cria o registro correspondente."""
    solicitacao = get_object_or_404(Solicitacao, pk=pk)
    
    if solicitacao.status != 'pendente':
        messages.warning(request, 'Esta solicitação já foi processada.')
        return redirect('lista_solicitacoes')
    
    with transaction.atomic():
        solicitacao.status = 'aprovada'
        solicitacao.aprovador = request.user
        solicitacao.data_resposta = timezone.now()
        solicitacao.save()
        
        # Criar o registro correspondente
        if solicitacao.tipo == 'treinamento':
            Treinamento.objects.create(
                colaborador=solicitacao.colaborador,
                nome_treinamento=solicitacao.nome_treinamento,
                data_realizacao=solicitacao.data_realizacao_treinamento or timezone.now().date(),
                status='Pendente'
            )
        elif solicitacao.tipo == 'exame':
            ExameCertificacao.objects.create(
                colaborador=solicitacao.colaborador,
                tipo=solicitacao.tipo_exame,
                data_realizacao=solicitacao.data_realizacao_exame or timezone.now().date(),
                data_vencimento=solicitacao.data_vencimento_exame or timezone.now().date()
            )
        elif solicitacao.tipo == 'epi':
            EPI.objects.create(
                colaborador=solicitacao.colaborador,
                nome_epi=solicitacao.nome_epi,
                data_entrega=solicitacao.data_entrega_epi or timezone.now().date(),
                validade=solicitacao.validade_epi or timezone.now().date()
            )
    
    messages.success(request, f'Solicitação aprovada e {solicitacao.get_tipo_display()} criado com sucesso.')
    return redirect('lista_solicitacoes')


@login_required
@user_passes_test(is_staff_user)
def rejeitar_solicitacao(request, pk):
    """Rejeita uma solicitação com justificativa."""
    solicitacao = get_object_or_404(Solicitacao, pk=pk)
    
    if solicitacao.status != 'pendente':
        messages.warning(request, 'Esta solicitação já foi processada.')
        return redirect('lista_solicitacoes')
    
    if request.method == 'POST':
        justificativa = request.POST.get('justificativa', '')
        solicitacao.status = 'rejeitada'
        solicitacao.aprovador = request.user
        solicitacao.data_resposta = timezone.now()
        solicitacao.justificativa_rejeicao = justificativa
        solicitacao.save()
        
        messages.success(request, 'Solicitação rejeitada.')
        return redirect('lista_solicitacoes')
    
    return render(request, 'solicitacoes/rejeitar.html', {'solicitacao': solicitacao})
