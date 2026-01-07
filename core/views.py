from urllib import request
from django.shortcuts import render
from rest_framework import generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate, login
from django.http import JsonResponse
from rest_framework import status as http_status  # Adicionei alias para evitar conflito
from rest_framework.permissions import IsAuthenticated, AllowAny
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes

from .models import Unidade, Sala, Status, Bem, Categoria
from .serializers import (
    UnidadeSerializer,
    SalaSerializer,
    StatusSerializer,
    BemSerializer,
    CategoriaSerializer,
)

# LOGOUT (CORRIGIDO)
@extend_schema(
    tags=['Autenticação'],
    summary="Logout de usuário",
    description="Encerra a sessão do usuário atual",
    request=None,  # Não tem corpo na requisição
    responses={
        200: {
            'type': 'object',
            'properties': {
                'detail': {
                    'type': 'string',
                    'example': 'Logout realizado com sucesso'
                }
            }
        }
    }
)
@api_view(["POST"])
def api_logout(request):
    from django.contrib.auth import logout
    logout(request)
    return JsonResponse({"detail": "Logout realizado com sucesso"}, status=200)

# CHECK AUTH (também precisa ser corrigido se existir)
@extend_schema(
    tags=['Autenticação'],
    summary="Verificar autenticação",
    description="Verifica se o usuário está autenticado",
    responses={
        200: {
            'type': 'object',
            'properties': {
                'authenticated': {'type': 'boolean', 'example': True},
                'username': {'type': 'string', 'example': 'admin'}
            }
        }
    }
)
@api_view(["GET"])
def check_auth(request):
    return JsonResponse({
        "authenticated": request.user.is_authenticated,
        "username": request.user.username if request.user.is_authenticated else None
    }, status=200)

# 1. VIEW DE LOGIN COM DOCUMENTAÇÃO
@extend_schema(
    tags=['Autenticação'],
    summary="Login de usuário",
    description="Autentica um usuário e inicia sessão",
    request={
        'application/json': {
            'type': 'object',
            'properties': {
                'username': {'type': 'string', 'example': 'admin'},
                'password': {'type': 'string', 'example': 'senha123'}
            }
        }
    },
    responses={
        200: {
            'type': 'object',
            'properties': {
                'detail': {'type': 'string', 'example': 'Login realizado com sucesso'}
            }
        },
        401: {
            'type': 'object',
            'properties': {
                'detail': {'type': 'string', 'example': 'Credenciais inválidas'}
            }
        }
    },
    examples=[
        OpenApiExample(
            'Login bem-sucedido',
            value={'username': 'admin', 'password': 'senha123'},
            request_only=True,
        ),
        OpenApiExample(
            'Resposta de sucesso',
            value={'detail': 'Login realizado com sucesso'},
            response_only=True,
            status_codes=['200']
        ),
    ]
)

@api_view(["POST"])
@permission_classes([AllowAny])
def api_login(request):
    username = request.data.get("username")
    password = request.data.get("password")
    user = authenticate(request, username=username, password=password)
    
    if user is None:
        return JsonResponse({"detail": "Credenciais inválidas"}, status=401)
    
    login(request, user)
    return JsonResponse({"detail": "Login realizado com sucesso"}, status=200)

# 2. VIEW DE UNIDADES
@extend_schema_view(
    list=extend_schema(
        tags=['Unidades'],
        summary="Listar todas as unidades",
        description="Retorna uma lista de todas as unidades organizacionais",
        responses={200: UnidadeSerializer(many=True)}
    ),
    create=extend_schema(
        tags=['Unidades'],
        summary="Criar nova unidade",
        description="Cria uma nova unidade organizacional",
        request=UnidadeSerializer,
        responses={201: UnidadeSerializer}
    )
)

class UnidadeListCreate(generics.ListCreateAPIView):
    queryset = Unidade.objects.all()
    serializer_class = UnidadeSerializer

# 3. VIEW DE SALAS
@extend_schema_view(
    list=extend_schema(
        tags=['Salas'],
        summary="Listar todas as salas",
        description="Retorna uma lista de todas as salas físicas",
        parameters=[
            OpenApiParameter(
                name='unidade',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Filtrar salas por unidade ID'
            )
        ],
        responses={200: SalaSerializer(many=True)}
    ),
    create=extend_schema(
        tags=['Salas'],
        summary="Criar nova sala",
        description="Cria uma nova sala física",
        request=SalaSerializer,
        responses={201: SalaSerializer}
    )
)

class SalaListCreate(generics.ListCreateAPIView):
    queryset = Sala.objects.all()
    serializer_class = SalaSerializer

# 4. VIEW DE STATUS
@extend_schema_view(
    list=extend_schema(
        tags=['Status'],
        summary="Listar todos os status",
        description="Retorna uma lista de todos os status disponíveis para bens",
        responses={200: StatusSerializer(many=True)}
    ),
    create=extend_schema(
        tags=['Status'],
        summary="Criar novo status",
        description="Cria um novo status para classificação de bens",
        request=StatusSerializer,
        responses={201: StatusSerializer}
    )
)

class StatusListCreate(generics.ListCreateAPIView):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer

# 5. VIEW DE BENS
@extend_schema_view(
    list=extend_schema(
        tags=['Bens'],
        summary="Listar todos os bens",
        description="Retorna uma lista de todos os bens patrimoniais com filtros opcionais",
        parameters=[
            OpenApiParameter(
                name='categoria',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Filtrar bens por categoria ID'
            ),
            OpenApiParameter(
                name='status',
                type=OpenApiTypes.INT,
                location=OpenApiParameter.QUERY,
                description='Filtrar bens por status ID'
            ),
            OpenApiParameter(
                name='search',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Buscar por nome, descrição ou número de série'
            )
        ],
        responses={200: BemSerializer(many=True)}
    ),
    create=extend_schema(
        tags=['Bens'],
        summary="Criar novo bem",
        description="Cadastra um novo bem patrimonial",
        request=BemSerializer,
        responses={201: BemSerializer}
    )
)

class BemListCreate(generics.ListCreateAPIView):
    queryset = Bem.objects.all()
    serializer_class = BemSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated()]

@extend_schema_view(
    retrieve=extend_schema(
        tags=['Bens'],
        summary="Detalhes de um bem",
        description="Retorna os detalhes completos de um bem específico",
        responses={200: BemSerializer}
    ),
    update=extend_schema(
        tags=['Bens'],
        summary="Atualizar bem",
        description="Atualiza todas as informações de um bem",
        request=BemSerializer,
        responses={200: BemSerializer}
    ),
    partial_update=extend_schema(
        tags=['Bens'],
        summary="Atualizar parcialmente um bem",
        description="Atualiza apenas alguns campos de um bem",
        request=BemSerializer,
        responses={200: BemSerializer}
    ),
    destroy=extend_schema(
        tags=['Bens'],
        summary="Excluir bem",
        description="Remove permanentemente um bem do sistema",
        responses={204: None}
    )
)

class BemDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Bem.objects.all()
    serializer_class = BemSerializer
    permission_classes = [IsAuthenticated]


# 6. VIEW DE CATEGORIAS
@extend_schema_view(
    list=extend_schema(
        tags=['Categorias'],
        summary="Listar todas as categorias",
        description="Retorna uma lista de todas as categorias de bens",
        responses={200: CategoriaSerializer(many=True)}
    ),
    create=extend_schema(
        tags=['Categorias'],
        summary="Criar nova categoria",
        description="Cria uma nova categoria para classificação de bens",
        request=CategoriaSerializer,
        responses={201: CategoriaSerializer}
    )
)

class CategoriaListCreate(generics.ListCreateAPIView):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer

# 7. VIEW PARA LOGOUT (OPCIONAL)
@extend_schema(
    tags=['Autenticação'],
    summary="Logout de usuário",
    description="Encerra a sessão do usuário atual",
    responses={
        200: {
            'type': 'object',
            'properties': {
                'detail': {'type': 'string', 'example': 'Logout realizado com sucesso'}
            }
        }
    }
)
@api_view(["POST"])
def api_logout(request):
    from django.contrib.auth import logout
    logout(request)
    return JsonResponse({"detail": "Logout realizado com sucesso"}, status=200)


# 8. VIEW PARA VERIFICAR AUTENTICAÇÃO (OPCIONAL)
@extend_schema(
    tags=['Autenticação'],
    summary="Verificar autenticação",
    description="Verifica se o usuário está autenticado",
    responses={
        200: {
            'type': 'object',
            'properties': {
                'authenticated': {'type': 'boolean'},
                'username': {'type': 'string', 'nullable': True}
            }
        }
    }
)
@api_view(["GET"])
def check_auth(request):
    return JsonResponse({
        "authenticated": request.user.is_authenticated,
        "username": request.user.username if request.user.is_authenticated else None
    }, status=200)