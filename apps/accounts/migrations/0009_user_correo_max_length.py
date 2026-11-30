"""Acota el correo de la cuenta a 225 caracteres.

Propósito: el tope del correo deja de ser el máximo del campo de Django.
Contexto: los correos ya guardados caben en 225; achicar la columna no
trunca datos válidos.
"""
from django.db import migrations, models


class Migration(migrations.Migration):
    """Reduce users.correo de 254 a 225."""

    dependencies = [
        ("accounts", "0008_user_can_create_farms"),
    ]

    operations = [
        migrations.AlterField(
            model_name="user",
            name="correo",
            field=models.EmailField(blank=True, max_length=225),
        ),
    ]
