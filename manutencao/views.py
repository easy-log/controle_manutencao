from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ManutencaoForm
from .models import Manutencao, Frota, FotoManutencao



def home(request):
    return render(request, 'manutencao/home.html')


def lista_manutencoes(request):
    frota_id = request.GET.get('frota')

    manutencoes = Manutencao.objects.all().order_by('-data')

    if frota_id:
        manutencoes = manutencoes.filter(frota_id=frota_id)

    frotas = Frota.objects.all()

    return render(request, 'manutencao/lista.html', {
        'manutencoes': manutencoes,
        'frotas': frotas
    })


def criar_manutencao(request):
    if request.method == 'POST':
        form = ManutencaoForm(request.POST, request.FILES)
        files = request.FILES.getlist('imagens')

        if form.is_valid():
            manutencao = form.save()

            for file in files:
                FotoManutencao.objects.create(
                    manutencao=manutencao,
                    imagem=file
                )

            return redirect('lista_manutencoes')
    else:
        form = ManutencaoForm()

    return render(request, 'manutencao/criar.html', {'form': form})




def detalhe_manutencao(request, pk):
    manutencao = get_object_or_404(Manutencao, pk=pk)
    return render(request, 'manutencao/detalhe.html', {
        'manutencao': manutencao
    })


def relatorio_frota(request):
    frota_id = request.GET.get('frota')
    data_inicio = request.GET.get('data_inicio')
    data_fim = request.GET.get('data_fim')

    frotas = Frota.objects.all()
    manutencoes = None
    total = 0

    if frota_id:
        manutencoes = Manutencao.objects.filter(frota_id=frota_id)

        if data_inicio:
            manutencoes = manutencoes.filter(data__gte=data_inicio)

        if data_fim:
            manutencoes = manutencoes.filter(data__lte=data_fim)

        manutencoes = manutencoes.order_by('-data')
        total = manutencoes.count()

    return render(request, 'manutencao/relatorio.html', {
        'frotas': frotas,
        'manutencoes': manutencoes,
        'total': total,
        'frota_selecionada': frota_id,
    })



def relatorio_pdf(request):
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Image as RLImage,
        PageBreak,
        Table as RLTable,
        TableStyle
    )
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.lib.pagesizes import A4
    from datetime import datetime
    import os

    frota_id = request.GET.get('frota')
    if not frota_id:
        return HttpResponse("Selecione uma frota.")

    frota = Frota.objects.get(id=frota_id)
    qs = Manutencao.objects.filter(frota_id=frota_id).order_by('-data')

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="relatorio_frota_{frota.numero}.pdf"'

    doc = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    titulo_style = styles["Heading1"]
    frota_style = styles["Heading2"]
    normal_style = styles["Normal"]

    elements = []

    # ======= CABEÇALHO =======

    logo_path = os.path.join(settings.BASE_DIR, 'static', 'img', 'logo.png')

    if os.path.exists(logo_path):
        logo = RLImage(logo_path, width=1.2*inch, height=1.2*inch)
    else:
        logo = ""

    titulo = Paragraph("<b>RELATORIO DE MANUTENÇÃO</b>", titulo_style)
    subtitulo = Paragraph(f"<b>{frota.numero}</b>", frota_style)

    header = RLTable([[logo, titulo], ["", subtitulo]], colWidths=[1.5*inch, 4.5*inch])
    header.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))

    elements.append(header)
    elements.append(Spacer(1, 0.15 * inch))

    elements.append(Paragraph(
        f"Emitido em: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        normal_style
    ))
    elements.append(Spacer(1, 0.25 * inch))

    # ======= REGISTROS =======

    for m in qs:

        # ----- DADOS DO VEÍCULO -----
        elements.append(Paragraph("<b>DADOS DO VEÍCULO</b>", styles["Heading4"]))
        elements.append(Spacer(1, 0.08 * inch))

        elements.append(Paragraph(f"<b>Data:</b> {m.data}", normal_style))
        elements.append(Paragraph(f"<b>Cliente:</b> {m.cliente.nome if m.cliente else ''}", normal_style))
        elements.append(Paragraph(f"<b>Marca:</b> {m.marca or ''}", normal_style))
        elements.append(Paragraph(f"<b>Tipo Veículo:</b> {m.tipo_veiculo or ''}", normal_style))

        elements.append(Spacer(1, 0.2 * inch))

        # ----- DADOS DO SERVIÇO -----
        elements.append(Paragraph("<b>DADOS DO SERVIÇO</b>", styles["Heading4"]))
        elements.append(Spacer(1, 0.08 * inch))

        elements.append(Paragraph(f"<b>Tipo Serviço:</b> {m.tipo_servico}", normal_style))
        elements.append(Paragraph(f"<b>Atendimento:</b> {m.tipo_atendimento}", normal_style))
        elements.append(Paragraph(f"<b>Status:</b> {m.status}", normal_style))
        elements.append(Paragraph(f"<b>Tipo Manutenção:</b> {m.tipo_manutencao}", normal_style))

        elements.append(Spacer(1, 0.2 * inch))

        # ----- OBSERVAÇÃO -----
        if m.observacao:
            elements.append(Paragraph("<b>OBSERVAÇÃO</b>", styles["Heading4"]))
            elements.append(Spacer(1, 0.05 * inch))
            elements.append(Paragraph(m.observacao, normal_style))
            elements.append(Spacer(1, 0.25 * inch))

        # ----- FOTOS -----
        lista_fotos = []

        if getattr(m, "imagem", None):
            lista_fotos.append(m.imagem.path)

        for foto in m.fotos.all():
            lista_fotos.append(foto.imagem.path)

        if lista_fotos:
            elements.append(Paragraph("<b>FOTOS DO SERVIÇO</b>", styles["Heading4"]))
            elements.append(Spacer(1, 0.1 * inch))

            imagens = []
            for caminho in lista_fotos:
                try:
                    img = RLImage(caminho)
                    img.drawHeight = 1.8 * inch
                    img.drawWidth = 1.8 * inch
                    imagens.append(img)
                except:
                    pass

            linhas = []
            for i in range(0, len(imagens), 3):
                linha = imagens[i:i+3]
                while len(linha) < 3:
                    linha.append("")
                linhas.append(linha)

            tabela_fotos = RLTable(linhas, colWidths=[2*inch]*3)
            tabela_fotos.setStyle(TableStyle([
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ]))

            elements.append(tabela_fotos)

        elements.append(PageBreak())

    doc.build(elements)
    return response


def editar_manutencao(request, pk):
    manutencao = get_object_or_404(Manutencao, pk=pk)

    if request.method == "POST":
        form = ManutencaoForm(request.POST, request.FILES, instance=manutencao)

        if form.is_valid():
            manutencao = form.save()

            # salvar novas fotos
            fotos = request.FILES.getlist("novas_fotos")
            for foto in fotos:
                FotoManutencao.objects.create(
                    manutencao=manutencao,
                    imagem=foto
                )

            return redirect("detalhe_manutencao", pk=manutencao.pk)
    else:
        form = ManutencaoForm(instance=manutencao)

    return render(request, "manutencao/editar.html", {
        "form": form,
        "manutencao": manutencao
    })


def deletar_manutencao(request, pk):
    manutencao = get_object_or_404(Manutencao, pk=pk)

    if request.method == "POST":
        manutencao.delete()
        return redirect("lista_manutencoes")

    return render(request, "manutencao/deletar.html", {"manutencao": manutencao})





def adicionar_fotos(request, pk):
    manutencao = get_object_or_404(Manutencao, pk=pk)

    if request.method == "POST":
        files = request.FILES.getlist("imagens")
        for file in files:
            FotoManutencao.objects.create(manutencao=manutencao, imagem=file)

        return redirect("detalhe_manutencao", pk=pk)

    return render(request, "manutencao/adicionar_fotos.html", {"manutencao": manutencao})


from .models import FotoManutencao

def deletar_foto(request, foto_id):
    foto = get_object_or_404(FotoManutencao, pk=foto_id)
    manutencao_id = foto.manutencao_id

    if request.method == "POST":
        foto.delete()
        return redirect("detalhe_manutencao", pk=manutencao_id)

    return render(request, "manutencao/deletar_foto.html", {
        "foto": foto,
        "manutencao_id": manutencao_id
    })


from django.http import JsonResponse

def carregar_frotas(request):
    cliente_id = request.GET.get('cliente_id')
    frotas = Frota.objects.filter(cliente_id=cliente_id).values('id', 'numero')
    return JsonResponse(list(frotas), safe=False)

from .models import FotoManutencao

def excluir_foto(request, foto_id):
    foto = get_object_or_404(FotoManutencao, id=foto_id)
    manutencao_id = foto.manutencao.id

    foto.delete()

    return redirect('editar_manutencao', pk=manutencao_id)