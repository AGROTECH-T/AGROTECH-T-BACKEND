"""Define los contratos de entrada y salida de la API de cuentas.

@author Cristian Deysdayr Jimenez
"""

from rest_framework import serializers

from apps.accounts.validators import (
    EMAIL_MAX,
    normalize_identification,
    normalize_name,
    normalize_phone,
    validate_password_strength,
)


class RegisterSerializer(serializers.Serializer):
    """Valida los datos requeridos para crear una cuenta."""

    first_name = serializers.CharField(max_length=25)
    last_name = serializers.CharField(max_length=25)
    identification = serializers.CharField(max_length=30)
    phone = serializers.CharField(max_length=30)
    correo = serializers.EmailField(
        max_length=EMAIL_MAX,
        error_messages={
            "max_length": f"el correo no puede superar {EMAIL_MAX} caracteres",
        },
    )
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=25)

    def validate(self, attrs: dict) -> dict:
        """Normaliza la cuenta y exige celular y correo."""
        attrs["first_name"] = normalize_name(attrs["first_name"], "primer nombre")
        attrs["last_name"] = normalize_name(attrs["last_name"], "primer apellido")
        attrs["identification"] = normalize_identification(attrs["identification"])
        attrs["phone"] = normalize_phone(attrs["phone"])
        attrs["correo"] = attrs["correo"].strip().lower()
        attrs["password"] = validate_password_strength(attrs["password"])
        return attrs


class ProfileUpdateSerializer(serializers.Serializer):
    """Valida los datos editables del perfil.

    El documento no se declara: la identificación nunca se modifica.
    """

    first_name = serializers.CharField(max_length=25)
    last_name = serializers.CharField(max_length=25)
    correo = serializers.EmailField()
    phone = serializers.CharField(max_length=30)

    def validate(self, attrs: dict) -> dict:
        """Normaliza el nombre, el correo y el celular recibidos."""
        if "first_name" in attrs:
            attrs["first_name"] = normalize_name(attrs["first_name"], "primer nombre")
        if "last_name" in attrs:
            attrs["last_name"] = normalize_name(attrs["last_name"], "primer apellido")
        if "correo" in attrs:
            correo = attrs["correo"].strip().lower()
            actual = str(self.context.get("current_correo") or "").strip().lower()
            if correo != actual and len(correo) > EMAIL_MAX:
                raise serializers.ValidationError(
                    {"correo": f"el correo no puede superar {EMAIL_MAX} caracteres"}
                )
            attrs["correo"] = correo
        if "phone" in attrs:
            attrs["phone"] = normalize_phone(attrs["phone"])
        return attrs


class LoginSerializer(serializers.Serializer):
    """Valida credenciales de inicio de sesión."""

    identification = serializers.CharField(max_length=30)
    password = serializers.CharField(trim_whitespace=False, max_length=25)

    def validate_identification(self, value: str) -> str:
        """Normaliza la identificación."""
        return normalize_identification(value)


class RecoverSerializer(serializers.Serializer):
    """Valida una solicitud de recuperación."""

    identification = serializers.CharField(max_length=30)
    method = serializers.ChoiceField(choices=("whatsapp", "sms", "correo"))

    def validate_identification(self, value: str) -> str:
        """Normaliza la identificación."""
        return normalize_identification(value)


class ConfirmSerializer(serializers.Serializer):
    """Valida el código antes de pedir la contraseña nueva."""

    identification = serializers.CharField(max_length=30)
    code = serializers.RegexField(r".*\d{6}.*", max_length=30)

    def validate_identification(self, value: str) -> str:
        """Normaliza la identificación."""
        return normalize_identification(value)


class VerificationConfirmSerializer(serializers.Serializer):
    """Valida el código de verificación de correo."""

    code = serializers.RegexField(r".*\d{6}.*", max_length=30)


class ResetSerializer(serializers.Serializer):
    """Valida el OTP y la contraseña nueva."""

    identification = serializers.CharField(max_length=30)
    code = serializers.RegexField(r".*\d{6}.*", max_length=30)
    password = serializers.CharField(trim_whitespace=False, max_length=25)

    def validate_identification(self, value: str) -> str:
        """Normaliza la identificación."""
        return normalize_identification(value)

    def validate_password(self, value: str) -> str:
        """Valida la contraseña nueva."""
        return validate_password_strength(value)


class TokenResponseSerializer(serializers.Serializer):
    """Documenta la respuesta que contiene un token."""

    token = serializers.CharField()


class LoginResponseSerializer(TokenResponseSerializer):
    """Documenta la respuesta de login con token y confirmación."""

    ok = serializers.BooleanField()


class CSRFTokenResponseSerializer(serializers.Serializer):
    """Documenta la respuesta que contiene el token CSRF."""

    token = serializers.CharField()


class AccountResponseSerializer(serializers.Serializer):
    """Documenta los datos visibles de la cuenta autenticada."""

    id = serializers.IntegerField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    identification = serializers.CharField()
    phone = serializers.CharField()
    correo = serializers.EmailField()
    is_active = serializers.BooleanField()
    email_verified = serializers.BooleanField(read_only=True)
    can_create_farms = serializers.BooleanField(read_only=True)
    can_create_first_farm = serializers.BooleanField(read_only=True)
    can_open_inactive_farms = serializers.BooleanField(read_only=True)
    is_superadmin = serializers.BooleanField()
    is_administrador = serializers.BooleanField()
    modulos = serializers.ListField(child=serializers.CharField())


class AdministradorFichaSerializer(serializers.Serializer):
    """Cuenta vista por el superadmin al nombrar administradores."""

    id = serializers.IntegerField()
    nombre = serializers.CharField()
    identification = serializers.CharField()
    correo = serializers.EmailField(allow_blank=True)
    activo = serializers.BooleanField()
    is_administrador = serializers.BooleanField()


class ListaAdministradoresSerializer(serializers.Serializer):
    """Pendientes de nombramiento y administradores ya creados."""

    pendientes = AdministradorFichaSerializer(many=True)
    administradores = AdministradorFichaSerializer(many=True)


class CrearAdministradorSerializer(serializers.Serializer):
    """Datos para que el superadmin cree un administrador."""

    first_name = serializers.CharField(max_length=25)
    last_name = serializers.CharField(max_length=25)
    identification = serializers.CharField(max_length=30)
    correo = serializers.EmailField(
        max_length=EMAIL_MAX,
        error_messages={
            "max_length": f"el correo no puede superar {EMAIL_MAX} caracteres",
        },
    )
    phone = serializers.CharField(max_length=30, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=25)

    def validate(self, attrs: dict) -> dict:
        """Normaliza la cuenta y exige una contraseña fuerte."""
        attrs["first_name"] = normalize_name(attrs["first_name"], "primer nombre")
        attrs["last_name"] = normalize_name(attrs["last_name"], "primer apellido")
        attrs["identification"] = normalize_identification(attrs["identification"])
        attrs["correo"] = attrs["correo"].strip().lower()
        attrs["phone"] = normalize_phone(attrs.get("phone") or "") if attrs.get("phone") else ""
        attrs["password"] = validate_password_strength(attrs["password"])
        return attrs


class SuccessResponseSerializer(serializers.Serializer):
    """Documenta una operación exitosa."""

    ok = serializers.BooleanField()


class RecoveryResponseSerializer(SuccessResponseSerializer):
    """Documenta el envío y vigencia del OTP."""

    wait = serializers.IntegerField()
