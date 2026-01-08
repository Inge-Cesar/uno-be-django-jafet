import graphene
from .mutations.login_mutation import LoginMutation
from .queries.auditoria_query import AuditoriaQuery
from .mutations.rol_mutation import CreateRolMutation, UpdateRolMutation, DeleteRolMutation
from .queries.rol_query import RolQuery
from .mutations.permiso_mutation import CreatePermisoMutation, UpdatePermisoMutation, DeletePermisoMutation
from .queries.permiso_query import PermisoQuery
from .mutations.usuario_mutation import RegisterUserMutation, UpdateUserMutation, DeleteUserMutation
from .queries.reporte_query import ReporteQuery
from .queries.usuario_query import UsuarioQuery

from .queries.rol_permiso_query import RolPermisoQuery
from .mutations.rol_permiso_mutation import AssignPermisoToRolMutation, RevokePermisoFromRolMutation
from .mutations.tipo_espacio_mutation import CreateTipoEspacioMutation, UpdateTipoEspacioMutation, DeleteTipoEspacioMutation
from .queries.tipo_espacio_query import TipoEspacioQuery
from .mutations.edificio_mutation import CreateEdificioMutation, UpdateEdificioMutation, DeleteEdificioMutation
from .queries.edificio_query import EdificioQuery
from .mutations.espacio_mutation import CreateEspacioMutation, UpdateEspacioMutation, DeleteEspacioMutation
from .queries.espacio_query import EspacioQuery
from .mutations.bloqueo_espacio_mutation import CreateBloqueoEspacioMutation, UpdateBloqueoEspacioMutation, DeleteBloqueoEspacioMutation
from .queries.bloqueo_espacio_query import BloqueoEspacioQuery
from .mutations.horario_espacio_mutation import CreateHorarioEspacioMutation, UpdateHorarioEspacioMutation, DeleteHorarioEspacioMutation
from .queries.horario_espacio_query import HorarioEspacioQuery
from .mutations.encargado_espacio_mutation import AssignEncargadoToEspacioMutation, RevokeEncargadoFromEspacioMutation
from .queries.encargado_espacio_query import EncargadoEspacioQuery
from .mutations.estado_reserva_mutation import CreateEstadoReservaMutation, UpdateEstadoReservaMutation, DeleteEstadoReservaMutation
from .queries.estado_reserva_query import EstadoReservaQuery
from .mutations.reserva_mutation import CreateReservaMutation, ApproveReservaMutation, RejectReservaMutation, CancelReservaMutation, MarkReservaInasistencia, AsignacionMasivaReservasMutation, ExpireReservasMutation
from .queries.reserva_query import ReservaQuery
from .queries.dashboard_query import DashboardQuery
from .mutations.estado_incidente_mutation import CreateEstadoIncidenteMutation, UpdateEstadoIncidenteMutation, DeleteEstadoIncidenteMutation
from .queries.estado_incidente_query import EstadoIncidenteQuery
from .mutations.incidente_mutation import CreateIncidenteMutation, UpdateIncidenteMutation, DeleteIncidenteMutation
from .queries.incidente_query import IncidenteQuery


class Mutations(graphene.ObjectType):
    # Mutación de autenticación
    login = LoginMutation.Field()

    # Mutaciones de Rol
    create_rol = CreateRolMutation.Field()
    update_rol = UpdateRolMutation.Field()
    delete_rol = DeleteRolMutation.Field()

    # Mutaciones de Permiso
    create_permiso = CreatePermisoMutation.Field()
    update_permiso = UpdatePermisoMutation.Field()
    delete_permiso = DeletePermisoMutation.Field()

    # Mutaciones de Rol-Permiso
    assign_permiso_to_rol = AssignPermisoToRolMutation.Field()
    revoke_permiso_from_rol = RevokePermisoFromRolMutation.Field()

    # Mutaciones de Usuario
    register_user = RegisterUserMutation.Field()
    update_user = UpdateUserMutation.Field()
    delete_user = DeleteUserMutation.Field()
    
    # Mutaciones de TipoEspacio
    create_tipo_espacio = CreateTipoEspacioMutation.Field()
    update_tipo_espacio = UpdateTipoEspacioMutation.Field()
    delete_tipo_espacio = DeleteTipoEspacioMutation.Field()
    
    # Mutaciones de Edificio
    create_edificio = CreateEdificioMutation.Field()
    update_edificio = UpdateEdificioMutation.Field()
    delete_edificio = DeleteEdificioMutation.Field()
    
    # Mutaciones de Espacio
    create_espacio = CreateEspacioMutation.Field()
    update_espacio = UpdateEspacioMutation.Field()
    delete_espacio = DeleteEspacioMutation.Field()
    
    # Mutaciones de BloqueoEspacio
    create_bloqueo_espacio = CreateBloqueoEspacioMutation.Field()
    update_bloqueo_espacio = UpdateBloqueoEspacioMutation.Field()
    delete_bloqueo_espacio = DeleteBloqueoEspacioMutation.Field()
    
    # Mutaciones de HorarioEspacio
    create_horario_espacio = CreateHorarioEspacioMutation.Field()
    update_horario_espacio = UpdateHorarioEspacioMutation.Field()
    delete_horario_espacio = DeleteHorarioEspacioMutation.Field()
    
    # Mutaciones de EncargadoEspacio
    assign_encargado_to_espacio = AssignEncargadoToEspacioMutation.Field()
    revoke_encargado_from_espacio = RevokeEncargadoFromEspacioMutation.Field()
    
    # Mutaciones de EstadoReserva
    create_estado_reserva = CreateEstadoReservaMutation.Field()
    update_estado_reserva = UpdateEstadoReservaMutation.Field()
    delete_estado_reserva = DeleteEstadoReservaMutation.Field()
    
    # Mutaciones de Reserva
    create_reserva = CreateReservaMutation.Field()
    approve_reserva = ApproveReservaMutation.Field()
    reject_reserva = RejectReservaMutation.Field()
    cancel_reserva = CancelReservaMutation.Field()
    mark_reserva_inasistencia = MarkReservaInasistencia.Field()
    asignacion_masiva_reservas = AsignacionMasivaReservasMutation.Field()
    expire_reservas = ExpireReservasMutation.Field()
    
   


    # Mutaciones de EstadoIncidente
    create_estado_incidente = CreateEstadoIncidenteMutation.Field()
    update_estado_incidente = UpdateEstadoIncidenteMutation.Field()
    delete_estado_incidente = DeleteEstadoIncidenteMutation.Field()

    # Mutaciones de Incidente
    create_incidente = CreateIncidenteMutation.Field()
    update_incidente = UpdateIncidenteMutation.Field()
    delete_incidente = DeleteIncidenteMutation.Field()
    
    
    

class Queries(
    UsuarioQuery, 
    RolQuery, 
    PermisoQuery, 
    EspacioQuery, 
    TipoEspacioQuery, 
    EdificioQuery, 
    ReservaQuery, 
    EstadoReservaQuery, 
    IncidenteQuery, 
    EstadoIncidenteQuery, 
    EncargadoEspacioQuery, 
    RolPermisoQuery,
    BloqueoEspacioQuery,
    HorarioEspacioQuery,
    AuditoriaQuery,
    DashboardQuery,
    ReporteQuery, # Nuevo
    graphene.ObjectType
):
    # Aquí se añadirán otras clases de Queries en el futuro
    pass