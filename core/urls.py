from django.urls import path
from . import views
from .views import (
    UnidadeListCreate,
    SalaListCreate,
    StatusListCreate,
    BemListCreate,
    BemDetail,
    CategoriaListCreate,
    api_login,
)

urlpatterns = [
    path("unidade/", UnidadeListCreate.as_view()),
    path("sala/", SalaListCreate.as_view()),
    path("status/", StatusListCreate.as_view()),
    path("bem/", BemListCreate.as_view()),
    path("bem/<int:pk>/", BemDetail.as_view()),
    path("categoria/", CategoriaListCreate.as_view()),
    path("login/", api_login),
     # Autenticação
    path('login/', views.api_login, name='api-login'),
    path('logout/', views.api_logout, name='api-logout'),
    path('check-auth/', views.check_auth, name='check-auth'),
    
    # CRUDs
    path('unidade/', views.UnidadeListCreate.as_view(), name='unidade-list'),
    path('sala/', views.SalaListCreate.as_view(), name='sala-list'),
    path('status/', views.StatusListCreate.as_view(), name='status-list'),
    path('categoria/', views.CategoriaListCreate.as_view(), name='categoria-list'),
    path('bem/', views.BemListCreate.as_view(), name='bem-list'),
    path('bem/<int:pk>/', views.BemDetail.as_view(), name='bem-detail'),
]