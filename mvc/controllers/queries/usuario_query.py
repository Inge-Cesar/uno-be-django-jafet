import graphene
from mvc.models import Usuario
from utils.decorators import login_required, permission_required
from ..mutations.usuario_mutation import UserType

class UsuarioQuery(graphene.ObjectType):
    """
    Queries para el modelo Usuario.
    """
    me = graphene.Field(UserType, description="Devuelve los datos del usuario actualmente autenticado.")
    all_users = graphene.List(UserType, description="Devuelve una lista de todos los usuarios. Solo para administradores.")
    user_by_id = graphene.Field(UserType, id=graphene.ID(required=True), description="Busca un usuario por su ID. Solo para administradores.")

    @login_required
    def resolve_me(self, info):
        """
        Resuelve la query para obtener los datos del usuario actual.
        """
        try:
            return Usuario.objects.select_related('rol').get(id=info.context.user_id)
        except Usuario.DoesNotExist:
            return None

    @login_required
    def resolve_all_users(self, info):
        """
        Resuelve la query para obtener todos los usuarios.
        - Admin (ID 1): Ve todos los usuarios.
        - Encargado (ID 2): Ve solo Docentes (ID 3) para asignaciones.
        """
        user = info.context.user
        queryset = Usuario.objects.select_related('rol')

        # Si es Admin (ID 1), ve todo
        if user.rol.id == 1:
            return queryset.all()

        # Si es Encargado (ID 2), solo ve Docentes (ID 3)
        if user.rol.id == 2:
            return queryset.filter(rol__id=3)
        
        # Otros roles: Verificar si tienen permiso explícito 'ver_usuarios'
        from mvc.models import RolPermiso
        try:
            RolPermiso.objects.get(rol=user.rol, permiso__codigo='ver_usuarios')
            return queryset.all()
        except RolPermiso.DoesNotExist:
            raise Exception("Permiso denegado. Se requiere permiso 'ver_usuarios'.")

    @permission_required('ver_usuarios')
    def resolve_user_by_id(self, info, id):
        """
        Resuelve la query para obtener un usuario por su ID.
        """
        return Usuario.objects.select_related('rol').filter(pk=id).first()