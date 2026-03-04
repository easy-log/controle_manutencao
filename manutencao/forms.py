
from .models import  Frota
from django import forms
from .models import Manutencao


class ManutencaoForm(forms.ModelForm):
    class Meta:
        model = Manutencao
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name, field in self.fields.items():
            field.widget.attrs.update({
                'class': 'form-control w-100',
                'style': 'height: 38px;'
            })

        # textarea maior
        self.fields['observacao'].widget.attrs.update({
            'class': 'form-control w-100',
            'rows': 4,
            'style': ''
        })

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # inicialmente não mostrar nenhuma frota até cliente ser escolhido
        self.fields['frota'].queryset = Frota.objects.none()

        if 'cliente' in self.data:
            try:
                cliente_id = int(self.data.get('cliente'))
                self.fields['frota'].queryset = Frota.objects.filter(cliente_id=cliente_id)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.cliente:
            self.fields['frota'].queryset = Frota.objects.filter(cliente=self.instance.cliente)