from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('colaboradores/', views.lista_colaboradores, name='lista_colaboradores'),
    path('colaboradores/novo/', views.novo_colaborador, name='novo_colaborador'),
    path('colaboradores/<int:pk>/credenciais/', views.editar_login_colaborador, name='editar_login_colaborador'),
    path('documentos/', views.lista_documentos, name='lista_documentos'),
    path('treinamentos/', views.lista_treinamentos, name='lista_treinamentos'),
    path('exames/', views.lista_exames, name='lista_exames'),
    path('epis/', views.lista_epis, name='lista_epis'),
    path('epis/<int:pk>/editar/', views.editar_epi, name='editar_epi'),
    path('upload/', views.upload, name='upload'),
    path('documentos/<int:pk>/excluir/', views.excluir_documento, name='excluir_documento'),
    # Solicitações
    path('solicitacoes/nova/', views.nova_solicitacao, name='nova_solicitacao'),
    path('solicitacoes/minhas/', views.minhas_solicitacoes, name='minhas_solicitacoes'),
    path('solicitacoes/', views.lista_solicitacoes, name='lista_solicitacoes'),
    path('solicitacoes/<int:pk>/aprovar/', views.aprovar_solicitacao, name='aprovar_solicitacao'),
    path('solicitacoes/<int:pk>/rejeitar/', views.rejeitar_solicitacao, name='rejeitar_solicitacao'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
