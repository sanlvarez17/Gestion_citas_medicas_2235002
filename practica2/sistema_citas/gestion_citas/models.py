from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse

from sistema_citas import settings

# Usuario personalizado
class Usuario(AbstractUser):
    TIPO_USUARIO = (
        ('Administrador', 'Administrador'),
        ('Medico', 'Medico'),
        ('Paciente', 'Paciente'),
    )
    tipo_usuario = models.CharField(max_length=20, choices=TIPO_USUARIO, default='Paciente')

    def save(self, *args, **kwargs):
        # Cifrar la contraseña solo si no está ya cifrada
        if not self.password.startswith('pbkdf2_'):
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username} ({self.tipo_usuario})"


class Especialidad(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Medico(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    especialidad = models.ForeignKey(Especialidad, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.usuario.username} ({self.especialidad.nombre})"

class Cita(models.Model):
    paciente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='citas_paciente')
    medico = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='citas_medico')
    especialidad = models.ForeignKey('Especialidad', on_delete=models.CASCADE, null=True, blank=True)
    fecha_hora = models.DateTimeField()
    estado = models.CharField(max_length=50)

    def __str__(self):
        return f'Cita con {self.medico} - {self.fecha_hora}'
     
# Historial clínico
class HistorialMedico(models.Model):
    paciente = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    diagnostico = models.TextField()
    tratamiento = models.TextField()
    fecha = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Historial de {self.paciente.username} - {self.fecha}"
    



