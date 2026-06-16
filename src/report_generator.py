import os
from datetime import datetime


def _badge(texto, cor):
    estilos = {
        'verde':    ('background:#d4edda;color:#155724;border:1px solid #c3e6cb', '✓'),
        'amarelo':  ('background:#fff3cd;color:#856404;border:1px solid #ffeeba', '⚠'),
        'vermelho': ('background:#f8d7da;color:#721c24;border:1px solid #f5c6cb', '✕'),
    }
    style, icon = estilos.get(cor, estilos['verde'])
    return (
        f'<span style="display:inline-block;padding:3px 10px;border-radius:4px;'
        f'font-size:12px;font-weight:600;{style}">{icon} {texto}</span>'
    )


def _card_grupo(row, is_vencedor):
    g = row['Grupos de usuários']
    lucro = row['lucro_liquido']
    roi   = row['roi_cashback']
    margem = row['margem_lucro_pct']
    compradores = int(row['compradores'])
    gmv   = row['vendas totais']
    cashback = row['cashback']
    comissao = row['comissão']

    # Status do grupo
    if is_vencedor:
        borda = '#28a745'
        header_bg = '#28a745'
        header_txt = 'white'
        status_badge = _badge('VENCEDOR — ESCALAR PARA 100%', 'verde')
    elif lucro < 0:
        borda = '#dc3545'
        header_bg = '#dc3545'
        header_txt = 'white'
        status_badge = _badge('PREJUÍZO', 'vermelho')
    elif lucro == 0:
        borda = '#ffc107'
        header_bg = '#ffc107'
        header_txt = '#333'
        status_badge = _badge('SEM RETORNO', 'amarelo')
    else:
        borda = '#6c757d'
        header_bg = '#6c757d'
        header_txt = 'white'
        status_badge = ''

    def linha(label, valor, destaque=False):
        peso = 'font-weight:600;color:#212529' if destaque else 'color:#495057'
        return (
            f'<tr>'
            f'<td style="padding:7px 12px;font-size:13px;color:#6c757d;width:50%">{label}</td>'
            f'<td style="padding:7px 12px;font-size:13px;{peso};text-align:right">{valor}</td>'
            f'</tr>'
        )

    lucro_fmt = f'R$ {lucro:,.0f}'
    if lucro < 0:
        lucro_fmt = f'<span style="color:#dc3545;font-weight:700">R$ {lucro:,.0f}</span>'
    elif lucro == 0:
        lucro_fmt = f'<span style="color:#856404;font-weight:700">R$ 0</span>'

    return f'''
    <div style="border:2px solid {borda};border-radius:8px;overflow:hidden;margin-bottom:16px">
      <div style="background:{header_bg};color:{header_txt};padding:10px 16px;display:flex;justify-content:space-between;align-items:center">
        <span style="font-size:15px;font-weight:700">{g}</span>
        {status_badge}
      </div>
      <table style="width:100%;border-collapse:collapse;background:#fff">
        <tbody>
          {linha('Lucro Líquido (comissão − cashback)', lucro_fmt, destaque=True)}
          {linha('ROI de Cashback (GMV / cashback)', f'{roi:.1f}x', destaque=True)}
          {linha('Margem sobre comissão', f'{margem:.1f}%')}
          {linha('Compradores únicos', f'{compradores:,}')}
          {linha('GMV (vendas totais)', f'R$ {gmv:,.0f}')}
          {linha('Comissão recebida', f'R$ {comissao:,.0f}')}
          {linha('Cashback distribuído', f'R$ {cashback:,.0f}')}
        </tbody>
      </table>
    </div>'''


def gerar_html(file_name, summary, decision_text, alertas):
    parceiro = summary['Grupos de usuários'].iloc[0]  # só pra data
    data_geracao = datetime.now().strftime('%d/%m/%Y às %H:%M')

    # Descobre vencedor (mesmo critério do analyzer)
    lucrativos = summary[summary['lucro_liquido'] > 0]
    if not lucrativos.empty:
        idx_vencedor = lucrativos['lucro_liquido'].idxmax()
    else:
        idx_vencedor = summary['lucro_liquido'].idxmax()
    grupo_vencedor = summary.loc[idx_vencedor, 'Grupos de usuários']

    # Cards dos grupos
    cards_html = ''
    for _, row in summary.iterrows():
        is_vencedor = row['Grupos de usuários'] == grupo_vencedor
        cards_html += _card_grupo(row, is_vencedor)

    # Bloco de alertas
    alertas_html = ''
    if alertas:
        itens = ''.join(
            f'<li style="margin-bottom:6px">{a}</li>' for a in alertas
        )
        tem_critico = any('CRITICO' in a or 'PREJUIZO' in a for a in alertas)
        alerta_bg  = '#f8d7da' if tem_critico else '#fff3cd'
        alerta_brd = '#f5c6cb' if tem_critico else '#ffeeba'
        alerta_txt = '#721c24' if tem_critico else '#856404'
        alertas_html = f'''
        <div style="background:{alerta_bg};border:1px solid {alerta_brd};border-radius:6px;
                    padding:14px 18px;margin-bottom:24px">
          <div style="font-weight:700;font-size:14px;color:{alerta_txt};margin-bottom:8px">
            ⚠ Alertas do Teste
          </div>
          <ul style="margin:0;padding-left:20px;color:{alerta_txt};font-size:13px">{itens}</ul>
        </div>'''

    # Decisão box
    tem_critico_global = any('CRITICO' in a or 'PREJUIZO' in a for a in alertas)
    decisao_bg  = '#f8d7da' if tem_critico_global else '#d4edda'
    decisao_brd = '#f5c6cb' if tem_critico_global else '#c3e6cb'
    decisao_txt = '#155724' if not tem_critico_global else '#721c24'

    html = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Relatório A/B — {file_name}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #f4f6f9;
      color: #333;
      padding: 32px 16px;
    }}
    .container {{
      max-width: 780px;
      margin: 0 auto;
    }}
    .header {{
      background: #1e6040;
      color: white;
      border-radius: 10px;
      padding: 28px 32px;
      margin-bottom: 28px;
    }}
    .header h1 {{
      font-size: 22px;
      font-weight: 700;
      margin-bottom: 4px;
    }}
    .header .sub {{
      font-size: 13px;
      opacity: 0.8;
    }}
    .section-title {{
      font-size: 14px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #6c757d;
      margin-bottom: 14px;
      padding-bottom: 6px;
      border-bottom: 2px solid #dee2e6;
    }}
    .decisao-box {{
      background: {decisao_bg};
      border: 1px solid {decisao_brd};
      border-radius: 8px;
      padding: 16px 20px;
      margin-bottom: 28px;
    }}
    .decisao-box .label {{
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      color: {decisao_txt};
      opacity: 0.7;
      margin-bottom: 4px;
    }}
    .decisao-box .texto {{
      font-size: 15px;
      font-weight: 600;
      color: {decisao_txt};
      line-height: 1.5;
    }}
    .footer {{
      text-align: center;
      font-size: 12px;
      color: #adb5bd;
      margin-top: 32px;
    }}
  </style>
</head>
<body>
  <div class="container">

    <div class="header">
      <h1>Análise de Teste A/B — Méliuz</h1>
      <div class="sub">Arquivo: {file_name} &nbsp;·&nbsp; Gerado em {data_geracao}</div>
    </div>

    <div class="decisao-box">
      <div class="label">Decisão</div>
      <div class="texto">{decision_text}</div>
    </div>

    {alertas_html}

    <div class="section-title">Desempenho por Grupo</div>
    {cards_html}

    <div class="footer">
      Méliuz · Time de Growth · Análise automatizada de testes A/B
    </div>

  </div>
</body>
</html>'''

    return html


def salvar_relatorio(file_name, summary, decision_text, alertas, output_dir='outputs'):
    os.makedirs(output_dir, exist_ok=True)
    base = file_name.replace('.csv', '')
    path = os.path.join(output_dir, f'relatorio_{base}.html')
    html = gerar_html(file_name, summary, decision_text, alertas)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    return path