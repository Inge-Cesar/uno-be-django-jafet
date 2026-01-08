import graphene
from graphene_django.types import DjangoObjectType
from graphene.types.generic import GenericScalar
from mvc.models import Auditoria
from utils.decorators import permission_required
from ..mutations.usuario_mutation import UserType

class AuditoriaType(DjangoObjectType):
    class Meta:
        model = Auditoria
        fields = ('id', 'usuario', 'accion', 'tabla_afectada', 'registro_id', 'fecha', 'datos')
    
    usuario = graphene.Field(UserType)
    datos = GenericScalar()

class AuditoriaQuery(graphene.ObjectType):
    """
    Queries para el modelo Auditoria.
    """
    all_auditorias = graphene.List(
        AuditoriaType,
        usuario_id=graphene.ID(),
        accion=graphene.String(),
        tabla_afectada=graphene.String(),
        registro_id=graphene.Int(),
        fecha_inicio=graphene.String(), # Formato ISO
        fecha_fin=graphene.String(), # Formato ISO
        search=graphene.String(),
        limit=graphene.Int(),
        offset=graphene.Int(),
        description="Devuelve una lista de auditorías con filtros avanzados."
    )
    
    auditoria_by_id = graphene.Field(AuditoriaType, id=graphene.ID(required=True))

    @permission_required('ver_auditoria')
    def resolve_all_auditorias(self, info, usuario_id=None, accion=None, tabla_afectada=None, registro_id=None, fecha_inicio=None, fecha_fin=None, search=None, limit=20, offset=0):
        qs = Auditoria.objects.all().select_related('usuario').order_by('-fecha')

        if usuario_id:
            qs = qs.filter(usuario_id=usuario_id)
        
        if accion:
            qs = qs.filter(accion__icontains=accion)
            
        if tabla_afectada:
            qs = qs.filter(tabla_afectada__iexact=tabla_afectada)
            
        if registro_id:
            qs = qs.filter(registro_id=registro_id)
            
        if fecha_inicio:
            qs = qs.filter(fecha__gte=fecha_inicio)
            
        if fecha_fin:
            qs = qs.filter(fecha__lte=fecha_fin)
            
        if search:
            # Búsqueda general en acción, tabla o usuario
            from django.db.models import Q
            qs = qs.filter(
                Q(accion__icontains=search) | 
                Q(tabla_afectada__icontains=search) |
                Q(usuario__nombre__icontains=search) |
                Q(usuario__apellido__icontains=search)
            )

        # Paginación básica
        if limit:
            qs = qs[offset:offset+limit]
            
        return qs

    @permission_required('ver_auditoria')
    def resolve_auditoria_by_id(self, info, id):
        return Auditoria.objects.filter(pk=id).first()
