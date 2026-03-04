from django.db import models
from django.core.exceptions import ValidationError


class Cliente(models.Model):
    TIPO_CHOICES = (
        ('empresa', 'Empresa'),
        ('particular', 'Particular'),
    )

    nome = models.CharField(max_length=150)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    telefone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.nome


class Frota(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name='veiculos',
        null=True,
        blank=True
    )

    numero = models.CharField(max_length=50)
    marca = models.CharField(max_length=100, blank=True, null=True)
    tipo_veiculo = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        if self.cliente:
            return f"{self.numero} - {self.cliente.nome}"
        return self.numero


class Manutencao(models.Model):

    TIPO_SERVICO = [
        ('PREVENTIVA', 'Preventiva'),
        ('CORRETIVA', 'Corretiva'),
    ]

    TIPO_ATENDIMENTO = [
        ('INTERNO', 'Interno'),
        ('EXTERNO', 'Externo'),
    ]

    STATUS = [
        ('PENDENTE', 'Pendente'),
        ('FINALIZADO', 'Finalizado'),
    ]

    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    frota = models.ForeignKey(
        Frota,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    placa_avulsa = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    data = models.DateField()

    tipo_servico = models.CharField(
        max_length=20,
        choices=TIPO_SERVICO
    )

    tipo_atendimento = models.CharField(
        max_length=20,
        choices=TIPO_ATENDIMENTO
    )

    tipo_manutencao = models.CharField(max_length=100)

    status = models.CharField(
        max_length=20,
        choices=STATUS
    )

    observacao = models.TextField(blank=True, null=True)

    imagem = models.ImageField(
        upload_to='manutencoes/',
        blank=True,
        null=True
    )

    criado_em = models.DateTimeField(auto_now_add=True)

    marca = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    tipo_veiculo = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    def save(self, *args, **kwargs):

        # Se escolher uma frota, copia marca e tipo automaticamente
        if self.frota:
            if not self.marca:
                self.marca = self.frota.marca

            if not self.tipo_veiculo:
                self.tipo_veiculo = self.frota.tipo_veiculo

        super().save(*args, **kwargs)

    def __str__(self):
        cliente_nome = self.cliente.nome if self.cliente else "Sem cliente"
        return f"{self.tipo_manutencao} - {cliente_nome}"


class FotoManutencao(models.Model):

    manutencao = models.ForeignKey(
        Manutencao,
        on_delete=models.CASCADE,
        related_name='fotos'
    )

    imagem = models.ImageField(
        upload_to='manutencoes/'
    )

    def __str__(self):
        return f"Foto manutenção {self.manutencao.id}"