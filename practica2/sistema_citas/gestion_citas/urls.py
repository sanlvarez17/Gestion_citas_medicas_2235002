from django.urls import path
from . import views

urlpatterns = [
    # 🔐 Autenticación
    path('', views.login_view, name='login'),
    path('registro/', views.registro_view, name='registro'),
    path('logout/', views.logout_view, name='logout'),

    # 👩‍⚕️ Funcionalidad de pacientes
    path('agendar_cita/', views.agendar_cita, name='agendar_cita'),
    path('obtener_medicos/<int:especialidad_id>/', views.obtener_medicos, name='obtener_medicos'),

    # 👨‍⚕️ Funcionalidad de médicos
    path('panel_medico/', views.panel_medico, name='panel_medico'),

    # 👥 Administración o lista de usuarios
    path('usuarios/', views.lista_usuarios, name='lista_usuarios'),
    
]
