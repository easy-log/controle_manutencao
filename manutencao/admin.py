from django.contrib import admin
from .models import Cliente, Frota, Manutencao, FotoManutencao


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nome", "tipo", "telefone")
    search_fields = ("nome",)


@admin.register(Frota)
class FrotaAdmin(admin.ModelAdmin):
    list_display = ("numero", "cliente", "marca", "tipo_veiculo")
    list_filter = ("cliente",)
    search_fields = ("numero", "marca")


@admin.register(Manutencao)
class ManutencaoAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "cliente",
        "frota",
        "marca",
        "tipo_veiculo",
        "data",
        "status",
    )

    list_filter = (
        "status",
        "tipo_servico",
        "tipo_atendimento",
        "cliente",
    )

    search_fields = (
        "tipo_manutencao",
        "observacao",
        "marca",
        "tipo_veiculo",
    )

    date_hierarchy = "data"


@admin.register(FotoManutencao)
class FotoManutencaoAdmin(admin.ModelAdmin):
    list_display = ("id", "manutencao")