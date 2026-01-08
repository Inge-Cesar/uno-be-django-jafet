import graphene
from mvc.controllers.schema import Mutations as MvcMutations, Queries as MvcQueries

class RootQuery(MvcQueries, graphene.ObjectType):
    # Clase raíz para todas las queries del proyecto
    pass

class RootMutation(MvcMutations, graphene.ObjectType):
    pass

schema = graphene.Schema(query=RootQuery, mutation=RootMutation)
