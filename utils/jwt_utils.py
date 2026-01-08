import jwt
import datetime
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin
from mvc.models import Usuario


def generate_token(user):
    """
    Genera un token JWT para un usuario.
    """
    payload = {
        'id': user.id,
        'rol': user.rol.nombre,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=1),  # Expira en 1 día
        'iat': datetime.datetime.utcnow()
    }
    
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return token

def decode_token(token):
    """
    Decodifica un token JWT y devuelve el payload.
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        # El token ha expirado
        return None
    except jwt.InvalidTokenError:
        # El token es inválido
        return None

class JWTMiddleware(MiddlewareMixin):
    """
    Middleware para autenticación con JWT.
    Intercepta las peticiones, valida el token y adjunta el usuario a `info.context`.
    """
    def process_request(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            request.user_id = None
            return

        try:
            # Espera un formato "Bearer <token>"
            token = auth_header.split(' ')[1]
            payload = decode_token(token)
            if payload:
                request.user_id = payload.get('id')
            else:
                request.user_id = None
        except (IndexError, jwt.InvalidTokenError):
            # Si el header no tiene el formato correcto o el token es inválido
            request.user_id = None