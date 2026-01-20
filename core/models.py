from pyclbr import Class
from django.db import models

class Unidade(models.Model):
    nome = models.CharField(max_length=120)
    endereco = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Unidade"
        verbose_name_plural = "Unidade"

class Sala(models.Model):
    unidade = models.ForeignKey(Unidade, on_delete=models.CASCADE, related_name="sala")
    nome = models.CharField(max_length=120)

    def __str__(self):
        return f"{self.unidade.nome} - {self.nome}"

    class Meta:
        verbose_name = "Sala"
        verbose_name_plural = "Sala"
    
class Status(models.Model):
    nome = models.CharField(max_length=100)   
    descricao = models.TextField(blank=True)

    def __str__(self):
        return self.nome

    class Meta:
        verbose_name = "Status"
        verbose_name_plural = "Status"

class Categoria(models.Model):
    nome = models.CharField(max_length=100)
    descricao = models.TextField(blank=True)

    def __str__(self):
        return self.nome    

    class Meta:
        verbose_name = "Categoria"
        verbose_name_plural = "Categoria"
            
class Bem(models.Model):
    nome = models.CharField(max_length=200)
    tombo = models.CharField(max_length=50, unique=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    unidade = models.ForeignKey(Unidade, on_delete=models.PROTECT, related_name="bem")
    sala = models.ForeignKey(Sala, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.ForeignKey(Status, on_delete=models.SET_NULL, null=True, blank=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nome} ({self.tombo})"

    class Meta:
        verbose_name = "Bem"
        verbose_name_plural = "Bem"