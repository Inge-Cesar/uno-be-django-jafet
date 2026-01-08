import graphene
import bcrypt
from mvc.models import Usuario
from utils.jwt_utils import generate_token
from .usuario_mutation import UserType

class LoginMutation(graphene.Mutation):
    """
    Mutación para el inicio de sesión de un usuario.
    Valida las credenciales y devuelve un token JWT si son correctas.
    """
    class Arguments:
        correo = graphene.String(required=True)
        contrasena = graphene.String(required=True)

    # Campos que devolverá la mutación
    token = graphene.String()
    success = graphene.Boolean()
    message = graphene.String()
    user = graphene.Field(UserType)

    def mutate(self, info, correo, contrasena):
        try:
            user = Usuario.objects.select_related('rol').get(correo=correo)
        except Usuario.DoesNotExist:
            return LoginMutation(success=False, message="Correo o contraseña incorrectos.")

        # Verificar la contraseña hasheada
        if bcrypt.checkpw(contrasena.encode('utf-8'), user.contrasena.encode('utf-8')):
            # Si la contraseña es correcta, generar el token
            token = generate_token(user)
            return LoginMutation(success=True, token=token, user=user, message="Inicio de sesión exitoso.")
        else:
            # Si la contraseña es incorrecta
            return LoginMutation(success=False, message="Correo o contraseña incorrectos.")