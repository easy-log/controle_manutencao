from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('manutencoes/', views.lista_manutencoes, name='lista_manutencoes'),
    path('nova/', views.criar_manutencao, name='criar_manutencao'),
    path('manutencao/<int:pk>/', views.detalhe_manutencao, name='detalhe_manutencao'),
    path('relatorio/', views.relatorio_frota, name='relatorio_frota'),
    path('relatorio/pdf/', views.relatorio_pdf, name='relatorio_pdf'),
    path('manutencao/<int:pk>/editar/', views.editar_manutencao, name='editar_manutencao'),
    path('manutencao/<int:pk>/deletar/', views.deletar_manutencao, name='deletar_manutencao'),
    path('manutencao/<int:pk>/fotos/', views.adicionar_fotos, name='adicionar_fotos'),
    path('foto/<int:foto_id>/deletar/', views.deletar_foto, name='deletar_foto'),
    path('ajax/carregar-frotas/', views.carregar_frotas, name='carregar_frotas'),
    path('foto/<int:foto_id>/excluir/', views.excluir_foto, name='excluir_foto'),


]
