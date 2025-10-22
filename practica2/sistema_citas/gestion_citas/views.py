import datetime
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Especialidad, Usuario, Cita, Medico
from django.views.decorators.csrf import csrf_exempt

# ---------------- LOGIN -----------------
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # 🔥 Redirigir según tipo de usuario
            if user.tipo_usuario == 'Medico':
                return redirect('panel_medico')
            elif user.tipo_usuario == 'Paciente':
                return redirect('agendar_cita')
            else:
                return redirect('lista_usuarios')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    return render(request, 'usuarios/login.html')


# ---------------- REGISTRO -----------------
def registro_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        tipo_usuario = request.POST.get('tipo_usuario', 'Paciente')

        if Usuario.objects.filter(username=username).exists():
            messages.error(request, 'Ese nombre de usuario ya existe.')
        else:
            Usuario.objects.create_user(username=username, password=password, tipo_usuario=tipo_usuario)
            messages.success(request, 'Cuenta creada correctamente. Ya puedes iniciar sesión.')
            return redirect('login')

    return render(request, 'usuarios/registro.html')


# ---------------- LOGOUT -----------------
def logout_view(request):
    logout(request)
    return redirect('login')


# ---------------- AGENDAR CITA -----------------
@login_required
def agendar_cita(request):
    if request.user.tipo_usuario != 'Paciente':
        return redirect('panel_medico')  # Redirige si no es paciente

    # 📋 Especialidades con médicos disponibles
    especialidades = Especialidad.objects.filter(medico__isnull=False).distinct()

    # 📅 Citas del paciente logueado
    citas = Cita.objects.filter(paciente=request.user).select_related('medico', 'especialidad').order_by('-fecha_hora')

    if request.method == 'POST':
        medico_id = request.POST.get('medico')
        especialidad_id = request.POST.get('especialidad')
        fecha_hora = request.POST.get('fecha_hora')

        if medico_id and especialidad_id and fecha_hora:
            try:
                from datetime import datetime
                fecha_hora_dt = datetime.fromisoformat(fecha_hora)
            except ValueError:
                messages.error(request, '⚠️ Formato de fecha y hora no válido.')
                return redirect('agendar_cita')

            # 🔥 Obtener el usuario del médico
            medico_usuario = Medico.objects.get(id=medico_id).usuario

            # 🚫 Validar que el médico no tenga otra cita a la misma hora
            if Cita.objects.filter(medico=medico_usuario, fecha_hora=fecha_hora_dt).exists():
                messages.error(request, '🚫 El médico ya tiene una cita en esa fecha y hora.')
                return redirect('agendar_cita')

            # ✅ Crear la cita
            Cita.objects.create(
                paciente=request.user,
                medico=medico_usuario,
                especialidad_id=especialidad_id,
                fecha_hora=fecha_hora_dt,
                estado='Pendiente'
            )
            messages.success(request, '✅ Cita agendada correctamente.')
            return redirect('agendar_cita')

    return render(request, 'usuarios/agendar_cita.html', {
        'especialidades': especialidades,
        'citas': citas,  # 👈 pasamos las citas al template
    })
  
# ---------------- LISTA USUARIOS (solo admin) -----------------
@login_required
def lista_usuarios(request):
    if not (request.user.is_superuser or request.user.tipo_usuario == 'Administrador'):
        return redirect('agendar_cita')

    usuarios = Usuario.objects.all()
    return render(request, 'usuarios/lista_usuarios.html', {'usuarios': usuarios})

@login_required
def panel_medico(request):
    if request.user.tipo_usuario != 'Medico':
        return redirect('agendar_cita')

    # Obtener el médico asociado al usuario logueado
    medico = get_object_or_404(Medico, usuario=request.user)

    # Obtener las citas del médico actual
    citas = Cita.objects.filter(medico=request.user)

    context = {
        'citas': citas,
        'nombre_medico': medico.usuario.first_name or medico.usuario.username,
        'especialidad': medico.especialidad.nombre,
    }
    return render(request, 'usuarios/panel_medico.html', context)


@login_required
def obtener_medicos(request, especialidad_id):
    """Retorna los médicos de una especialidad para AJAX."""
    medicos = Medico.objects.filter(especialidad_id=especialidad_id)
    data = [
        {"id": medico.id, "nombre": medico.usuario.username}
        for medico in medicos
    ]
    return JsonResponse({"medicos": data})



