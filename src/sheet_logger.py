import gspread
from google.oauth2.service_account import Credentials
from gspread_formatting import (
    cellFormat, textFormat, color,
    format_cell_range,
    set_frozen, set_column_width, set_row_height,
    border, borders,
)


# ── Paleta de cores ────────────────────────────────────────────────
VERDE_HEADER  = color(0.118, 0.376, 0.235)   # #1E6040
BRANCO        = color(1, 1, 1)
CINZA_CLARO   = color(0.953, 0.953, 0.953)   # #F3F3F3
AMARELO_AVISO = color(1.0, 0.949, 0.8)       # #FFF2CC
VERMELHO_SOFT = color(0.988, 0.894, 0.894)   # #FCE4E4
VERDE_DECISAO = color(0.851, 0.937, 0.855)   # #D9EFD9
BORDA_COR     = color(0.8, 0.8, 0.8)         # #CCCCCC


def _solid_border():
    return borders(
        top=border('SOLID', color=BORDA_COR),
        bottom=border('SOLID', color=BORDA_COR),
        left=border('SOLID', color=BORDA_COR),
        right=border('SOLID', color=BORDA_COR),
    )


class SheetLogger:
    def __init__(self, credentials_path, spreadsheet_url):
        scope = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive",
        ]
        creds = Credentials.from_service_account_file(credentials_path, scopes=scope)
        self.client = gspread.authorize(creds)
        self.sheet = self.client.open_by_url(spreadsheet_url).get_worksheet(0)
        self._ensure_headers()

    # ── Cabeçalho ─────────────────────────────────────────────────
    def _ensure_headers(self):
        headers = ["Nome do Teste", "Descrição", "Métricas por Grupo", "Decisão", "Alertas"]
        atual = self.sheet.row_values(1)
        if atual != headers:
            # Sobrescreve linha 1 sem empurrar dados existentes
            self.sheet.update('A1:E1', [headers])

        header_fmt = cellFormat(
            backgroundColor=VERDE_HEADER,
            textFormat=textFormat(bold=True, foregroundColor=BRANCO, fontSize=10),
            horizontalAlignment='CENTER',
            verticalAlignment='MIDDLE',
            wrapStrategy='WRAP',
            borders=_solid_border(),
        )
        format_cell_range(self.sheet, 'A1:E1', header_fmt)
        set_frozen(self.sheet, rows=1)
        set_row_height(self.sheet, '1', 32)

        for col, width in zip(['A', 'B', 'C', 'D', 'E'], [160, 200, 310, 280, 220]):
            set_column_width(self.sheet, col, width)

    # ── Linha de dados ─────────────────────────────────────────────
    def log_test_result(self, test_name, description, metrics_text, decision, alertas=None):
        alertas = alertas or []
        alertas_text = "\n".join(alertas) if alertas else "Sem alertas."

        row_data = [test_name, description, metrics_text, decision, alertas_text]
        self.sheet.append_row(row_data, value_input_option='RAW')

        all_values = self.sheet.get_all_values()
        row_idx = len(all_values)  # 1-based

        bg = CINZA_CLARO if row_idx % 2 == 0 else BRANCO

        # Formato base da linha
        format_cell_range(self.sheet, f'A{row_idx}:E{row_idx}', cellFormat(
            backgroundColor=bg,
            textFormat=textFormat(fontSize=9),
            verticalAlignment='TOP',
            wrapStrategy='WRAP',
            borders=_solid_border(),
        ))

        # Coluna A — nome em negrito
        format_cell_range(self.sheet, f'A{row_idx}', cellFormat(
            backgroundColor=bg,
            textFormat=textFormat(bold=True, fontSize=9),
            verticalAlignment='TOP',
            wrapStrategy='WRAP',
            borders=_solid_border(),
        ))

        # Coluna C — métricas em Courier New
        format_cell_range(self.sheet, f'C{row_idx}', cellFormat(
            backgroundColor=bg,
            textFormat=textFormat(fontFamily='Courier New', fontSize=8),
            verticalAlignment='TOP',
            wrapStrategy='WRAP',
            borders=_solid_border(),
        ))

        # Coluna D — decisão verde ou vermelho
        tem_critico = any('CRITICO' in a or 'PREJUIZO' in a for a in alertas)
        format_cell_range(self.sheet, f'D{row_idx}', cellFormat(
            backgroundColor=VERMELHO_SOFT if tem_critico else VERDE_DECISAO,
            textFormat=textFormat(bold=True, fontSize=9),
            verticalAlignment='TOP',
            wrapStrategy='WRAP',
            borders=_solid_border(),
        ))

        # Coluna E — alertas amarelo ou vermelho
        if alertas and alertas_text != "Sem alertas.":
            format_cell_range(self.sheet, f'E{row_idx}', cellFormat(
                backgroundColor=VERMELHO_SOFT if tem_critico else AMARELO_AVISO,
                textFormat=textFormat(fontSize=9),
                verticalAlignment='TOP',
                wrapStrategy='WRAP',
                borders=_solid_border(),
            ))