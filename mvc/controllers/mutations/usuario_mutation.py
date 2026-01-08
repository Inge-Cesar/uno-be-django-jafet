import graphene
import bcrypt
from django.db import IntegrityError
from mvc.models import Usuario, Rol, Auditoria
from utils.decorators import login_required, permission_required
from graphene_file_upload.scalars import Upload
from .rol_mutation import RolType


class UserType(graphene.ObjectType):
    """Define la estructura de un usuario para las respuestas de GraphQL."""
    id = graphene.ID()
    nombre = graphene.String()
    apellido = graphene.String()
    correo = graphene.String()
    cedula_identidad = graphene.String()
    codigo_institucional = graphene.String()
    imagen = graphene.String()
    imagen = graphene.String()
    rol = graphene.Field(RolType)
    username = graphene.String(description="Alias para el correo, para compatibilidad.")
    carrera = graphene.String()

    def resolve_username(self, info):
        return self.correo

    def resolve_imagen(self, info):
        """
        Resuelve el campo 'imagen' para devolver la URL completa del archivo.
        """
        if self.imagen:
            # Si ya es una URL completa, no intentes reconstruirla
            try:
                return info.context.build_absolute_uri(self.imagen.url)
            except Exception:
                return str(self.imagen)
        return None


class RegisterUserMutation(graphene.Mutation):
    """Mutación para registrar un nuevo usuario."""
    class Arguments:
        nombre = graphene.String(required=True)
        apellido = graphene.String(required=True)
        correo = graphene.String(required=True)
        cedula_identidad = graphene.String(required=True)
        codigo_institucional = graphene.String(required=True)
        contrasena = graphene.String(required=True)
        rol_id = graphene.ID(required=True)
        imagen = Upload()
        carrera = graphene.String()

    user = graphene.Field(UserType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('crear_usuario')
    def mutate(
        self,
        info,
        nombre,
        apellido,
        correo,
        cedula_identidad,
        codigo_institucional,
        contrasena,
        rol_id,
        imagen=None,
        carrera=None
    ):
        # ================= DEBUG PRINTS =================
        print("========== RegisterUserMutation ==========")
        print("CONTENT_TYPE:", info.context.META.get("CONTENT_TYPE"))
        print("METHOD:", info.context.method)
        print("FILES (request.FILES):", getattr(info.context, "FILES", None))
        print("POST (request.POST):", getattr(info.context, "POST", None))
        print("imagen arg:", repr(imagen), "type:", type(imagen))
        print("==========================================")

        try:
            # Hashear la contraseña antes de guardarla
            hashed_password = bcrypt.hashpw(
                contrasena.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')

            rol = Rol.objects.get(pk=rol_id)

            # Validar carrera si el rol es encargado (ID 2) o docente (ID 3)
            if rol.id in [2, 3] and not carrera:
                rol_nombre = "encargado" if rol.id == 2 else "docente"
                return RegisterUserMutation(success=False, message=f"Debe seleccionar una carrera para el {rol_nombre}.")
            
            # Si es admin (ID 1), ignoramos/limpiamos carrera
            if rol.id == 1:
                carrera = None

            # Paso 1: Crear el usuario sin la imagen
            user = Usuario(
                nombre=nombre,
                apellido=apellido,
                correo=correo,
                cedula_identidad=cedula_identidad,
                codigo_institucional=codigo_institucional,
                contrasena=hashed_password,
                rol=rol,
                carrera=carrera
            )

            # Paso 2: Asignar la imagen si llegó algo
            if imagen:
                print(">> Asignando imagen al usuario:", imagen, type(imagen))
                user.imagen = imagen
            else:
                print(">> NO llegó imagen (imagen es None o falsy)")

            user.save()
            print(">> Usuario guardado. ID:", user.id, "imagen:", user.imagen)

            return RegisterUserMutation(
                user=user,
                success=True,
                message="Usuario registrado exitosamente."
            )
        except Rol.DoesNotExist:
            print(">> ERROR: Rol no existe:", rol_id)
            return RegisterUserMutation(
                user=None,
                success=False,
                message="El rol especificado no existe."
            )
        except IntegrityError as e:
            print(">> IntegrityError:", e)
            if 'correo' in str(e):
                return RegisterUserMutation(
                    user=None,
                    success=False,
                    message="El correo electrónico ya está en uso."
                )
            if 'cedula_identidad' in str(e):
                return RegisterUserMutation(
                    user=None,
                    success=False,
                    message="La cédula de identidad ya está registrada."
                )
            if 'codigo_institucional' in str(e):
                return RegisterUserMutation(
                    user=None,
                    success=False,
                    message="El código institucional ya está en uso."
                )
            return RegisterUserMutation(
                user=None,
                success=False,
                message="Error de integridad de datos."
            )


class UpdateUserMutation(graphene.Mutation):
    """Actualiza un usuario existente. Un usuario puede actualizar sus propios datos, o un admin puede actualizar cualquier usuario."""
    class Arguments:
        id = graphene.ID(required=True)
        nombre = graphene.String()
        apellido = graphene.String()
        correo = graphene.String()
        cedula_identidad = graphene.String()
        codigo_institucional = graphene.String()
        imagen = Upload()
        rol_id = graphene.ID()
        contrasena = graphene.String()
        carrera = graphene.String()

    user = graphene.Field(UserType)
    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('editar_usuario')
    def mutate(self, info, id, **kwargs):
        # ================= DEBUG PRINTS =================
        print("========== UpdateUserMutation ==========")
        print("ID a actualizar:", id)
        print("CONTENT_TYPE:", info.context.META.get("CONTENT_TYPE"))
        print("METHOD:", info.context.method)
        print("FILES (request.FILES):", getattr(info.context, "FILES", None))
        print("POST (request.POST):", getattr(info.context, "POST", None))
        print("kwargs recibidos:", kwargs)
        print("kwargs.get('imagen'):", kwargs.get('imagen'), "type:", type(kwargs.get('imagen')))
        print("========================================")
        # ==============================================
        try:
            current_user = Usuario.objects.select_related('rol').get(id=info.context.user_id)
            user_to_update = Usuario.objects.get(pk=id)

            # Solo un admin (ID 1) o el propio usuario puede actualizar
            if current_user.rol.id != 1 and str(current_user.id) != str(id):
                raise Exception("Permiso denegado. No puede actualizar este usuario.")

            # Si se intenta cambiar el rol, verificar si el usuario actual es admin (ID 1)
            if 'rol_id' in kwargs and current_user.rol.id != 1:
                raise Exception("Permiso denegado. Solo un admin puede cambiar el rol de un usuario.")

            # Si se está subiendo una nueva imagen y ya existe una antigua, eliminar la antigua.
            if 'imagen' in kwargs and kwargs.get('imagen') is not None and user_to_update.imagen:
                print(f">> Eliminando imagen antigua: {user_to_update.imagen.name}")
                # El argumento save=False evita que se guarde el modelo en este punto.
                user_to_update.imagen.delete(save=False)

            # Actualizar campos
            for key, value in kwargs.items():
                if value is None:
                    continue  # Ignorar campos no proporcionados

                if key == 'contrasena' and value:
                    hashed_password = bcrypt.hashpw(
                        value.encode('utf-8'),
                        bcrypt.gensalt()
                    ).decode('utf-8')
                    user_to_update.contrasena = hashed_password
                elif key == 'rol_id':
                    user_to_update.rol_id = value  # Asignar directamente el ID del rol
                elif key != 'id':
                    setattr(user_to_update, key, value)

            user_to_update.save()
            print(">> Usuario actualizado. ID:", user_to_update.id, "imagen:", user_to_update.imagen)

            # Preparamos los datos para la auditoría, excluyendo la imagen
            audit_data = {k: v for k, v in kwargs.items() if k != 'imagen'}
            if 'imagen' in kwargs and kwargs['imagen'] is not None:
                audit_data['imagen'] = user_to_update.imagen.name

            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ACTUALIZAR_USUARIO',
                tabla_afectada='usuario',
                registro_id=user_to_update.id,
                datos=audit_data
            )
            return UpdateUserMutation(
                user=user_to_update,
                success=True,
                message="Usuario actualizado exitosamente."
            )
        except Usuario.DoesNotExist:
            print(">> ERROR: Usuario no existe:", id)
            return UpdateUserMutation(
                user=None,
                success=False,
                message="El usuario no existe."
            )
        except Rol.DoesNotExist:
            print(">> ERROR: Rol no existe en update:", kwargs.get('rol_id'))
            return UpdateUserMutation(
                user=None,
                success=False,
                message="El rol especificado no existe."
            )
        except IntegrityError as e:
            print(">> IntegrityError en update:", e)
            if 'correo' in str(e):
                return UpdateUserMutation(
                    user=None,
                    success=False,
                    message="El correo electrónico ya está en uso."
                )
            if 'cedula_identidad' in str(e):
                return UpdateUserMutation(
                    user=None,
                    success=False,
                    message="La cédula de identidad ya está registrada."
                )
            if 'codigo_institucional' in str(e):
                return UpdateUserMutation(
                    user=None,
                    success=False,
                    message="El código institucional ya está en uso."
                )
            return UpdateUserMutation(
                user=None,
                success=False,
                message="Error de integridad de datos."
            )
        except Exception as e:
            print(">> Exception en update:", e)
            return UpdateUserMutation(
                user=None,
                success=False,
                message=str(e)
            )


class DeleteUserMutation(graphene.Mutation):
    """Elimina un usuario. Solo para admines."""
    class Arguments:
        id = graphene.ID(required=True)

    success = graphene.Boolean()
    message = graphene.String()

    @permission_required('eliminar_usuario')
    def mutate(self, info, id):
        try:
            user = Usuario.objects.get(pk=id)

            # No permitir que un admin se elimine a sí mismo
            if str(info.context.user_id) == str(id):
                return DeleteUserMutation(success=False, message="No puede eliminarse a sí mismo.")

            # Auditoría
            Auditoria.objects.create(
                usuario_id=info.context.user_id,
                accion='ELIMINAR_USUARIO',
                tabla_afectada='usuario',
                registro_id=user.id,
                datos={'correo': user.correo}
            )
            user.delete()
            return DeleteUserMutation(
                success=True,
                message="Usuario eliminado exitosamente."
            )
        except Usuario.DoesNotExist:
            print(">> ERROR: Usuario no existe en delete:", id)
            return DeleteUserMutation(
                success=False,
                message="El usuario no existe."
            )
