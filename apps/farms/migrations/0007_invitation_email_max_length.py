"""Acota los correos de la invitación a 225 caracteres.

Propósito: el destinatario y el correo pendiente usan el mismo tope que
la cuenta.
Contexto: achica email y pending_email; no cambia el resto de la invitación.
"""
from django.db import migrations, models


class Migration(migrations.Migration):
    """Reduce los correos de FarmInvitation de 254 a 225."""

    dependencies = [
        ("farms", "0006_farminvitation_code_hash"),
    ]

    operations = [
        migrations.AlterField(
            model_name="farminvitation",
            name="email",
            field=models.EmailField(max_length=225),
        ),
        migrations.AlterField(
            model_name="farminvitation",
            name="pending_email",
            field=models.EmailField(blank=True, max_length=225, null=True),
        ),
    ]
