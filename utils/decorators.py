from functools import wraps
from mvc.models import Usuario, EncargadoEspacio, Reserva, RolPermiso, Permiso

def login_required(fn):
    """
    Decorador para queries/mutaciones que solo requieren que el usuario esté autenticado.
    """
    @wraps(fn)
    def wrapper(self, info, **kwargs):
        user_id = info.context.user_id
        if not user_id:
            raise Exception("Autenticación requerida. Por favor, inicie sesión.")

        try:
            # Obtenemos el usuario y lo adjuntamos al contexto para que esté disponible en los resolvers.
            user = Usuario.objects.select_related('rol').get(id=user_id)
            info.context.user = user
        except Usuario.DoesNotExist:
            raise Exception("Usuario no encontrado. Token inválido.")

        return fn(self, info, **kwargs)
    return wrapper

def permission_required(permiso_codigo):
    """
    Decorador para queries/mutaciones que requieren un permiso específico.
    Verifica que el usuario tenga el permiso asignado a través de su rol.
    
    Args:
        permiso_codigo: El código del permiso requerido (ej: 'crear_reserva', 'ver_usuarios')
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(self, info, **kwargs):
            user_id = info.context.user_id
            if not user_id:
                raise Exception("Autenticación requerida. Por favor, inicie sesión.")

            try:
                user = Usuario.objects.select_related('rol').get(id=user_id)
                info.context.user = user
                
                # Verificar si el usuario tiene el permiso a través de su rol
                tiene_permiso = RolPermiso.objects.filter(
                    rol=user.rol,
                    permiso__codigo=permiso_codigo
                ).exists()
                
                if not tiene_permiso:
                    # Intentar obtener el nombre del permiso para un mensaje más descriptivo
                    try:
                        permiso = Permiso.objects.get(codigo=permiso_codigo)
                        raise Exception(f"Permiso denegado. Se requiere el permiso '{permiso.nombre}' ({permiso_codigo}).")
                    except Permiso.DoesNotExist:
                        raise Exception(f"Permiso denegado. Se requiere el permiso '{permiso_codigo}'.")
                
            except Usuario.DoesNotExist:
                raise Exception("Usuario no encontrado. Token inválido.")

            return fn(self, info, **kwargs)
        return wrapper
    return decorator

def admin_required(fn):
    """
    Decorador para mutaciones de GraphQL que requieren permisos de administrador.
    Verifica que el usuario esté autenticado y tenga el rol 'Administrador'.
    """
    @wraps(fn)
    def wrapper(self, info, **kwargs):
        user_id = info.context.user_id

        if not user_id:
            # Si no hay user_id en el contexto, el token no es válido o no se proporcionó.
            raise Exception("Autenticación requerida. Por favor, inicie sesión.")

        try:
            user = Usuario.objects.select_related('rol').get(id=user_id)
            if user.rol.id != 1:  # ID 1 = admin
                # El usuario está autenticado pero no es administrador.
                raise Exception("Permiso denegado. Se requiere rol de Administrador.")
        except Usuario.DoesNotExist:
            # El ID del usuario en el token no corresponde a un usuario válido.
            raise Exception("Usuario no encontrado. Token inválido.")

        # Si todas las validaciones pasan, ejecuta la mutación original.
        return fn(self, info, **kwargs)
    return wrapper

def is_encargado_or_admin(fn):
    """
    Decorador para mutaciones que requieren ser admin o el encargado del espacio asociado.
    Este decorador asume que la mutación recibe un 'id' que corresponde al PK de una Reserva.
    """
    @wraps(fn)
    def wrapper(self, info, **kwargs):
        user_id = info.context.user_id
        if not user_id:
            raise Exception("Autenticación requerida. Por favor, inicie sesión.")

        reserva_id = kwargs.get('id')
        if not reserva_id:
            raise Exception("ID de reserva no proporcionado en la mutación.")

        try:
            user = Usuario.objects.select_related('rol').get(id=user_id)
            reserva = Reserva.objects.filter(pk=reserva_id).first()

            if not reserva:
                raise Exception("Reserva no encontrada.")

            # Inyectamos el espacio_id en los kwargs para que la mutación lo pueda usar.
            kwargs['espacio_id'] = reserva.espacio_id

            # Si es admin (ID 1), tiene permiso.
            if user.rol.id == 1:
                return fn(self, info, **kwargs)

            # Si no es admin, verificamos si es encargado de ese espacio específico.
            is_encargado = EncargadoEspacio.objects.filter(usuario=user, espacio=reserva.espacio).exists()
            if is_encargado:
                return fn(self, info, **kwargs)

            raise Exception("Permiso denegado. Se requiere ser Administrador o Encargado del espacio.")
        except Usuario.DoesNotExist:
            raise Exception("Usuario no encontrado. Token inválido.")
    return wrapper
