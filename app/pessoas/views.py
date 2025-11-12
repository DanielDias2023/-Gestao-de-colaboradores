from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from .forms import UserRegisterForm, PessoaForm, DocumentoForm
from .models import Documento

def is_staff_user(user):
    return user.is_staff or user.is_superuser

def login_view(request):
    """Login que aceita usuário OU email no mesmo campo."""
    if request.method == 'POST':
        username_or_email = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username_or_email, password=password)
        if not user:
            # tentar por email
            from django.contrib.auth.models import User
            try:
                u = User.objects.get(email__iexact=username_or_email)
                user = authenticate(request, username=u.username, password=password)
            except User.DoesNotExist:
                user = None
        if user:
            login(request, user)
            next_url = request.GET.get('next') or 'dashboard'
            return redirect(next_url)
        else:
            return render(request, 'login.html', {'form': {'errors': True}})
    return render(request, 'login.html')

@login_required
@user_passes_test(is_staff_user)
def register(request):
    if request.method == 'POST':
        user_form = UserRegisterForm(request.POST)
        pessoa_form = PessoaForm(request.POST)
        if user_form.is_valid() and pessoa_form.is_valid():
            user = user_form.save()
            user.set_password(user.password)
            user.save()
            pessoa = pessoa_form.save(commit=False)
            pessoa.user = user
            pessoa.save()
            return redirect('login')
    else:
        user_form = UserRegisterForm()
        pessoa_form = PessoaForm()
    return render(request, 'register.html', {'user_form': user_form, 'pessoa_form': pessoa_form})

@login_required
def dashboard(request):
    documentos = Documento.objects.filter(pessoa__user=request.user)
    return render(request, 'dashboard.html', {'documentos': documentos})

@login_required
def upload_documento(request):
    if request.method == 'POST':
        form = DocumentoForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.pessoa = request.user.pessoa
            doc.save()
            return redirect('dashboard')
    else:
        form = DocumentoForm()
    return render(request, 'upload.html', {'form': form})
