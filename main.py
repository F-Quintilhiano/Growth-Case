import sys
import os
import traceback
from dotenv import load_dotenv
from src.processor import GrowthProcessor
from src.analyzer import GrowthAnalyzer
from src.sheet_logger import SheetLogger
from src.report_generator import salvar_relatorio

load_dotenv()


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 main.py data/arquivo.csv")
        return

    file_path = sys.argv[1]
    file_name = os.path.basename(file_path)

    SPREADSHEET_URL  = os.getenv("SPREADSHEET_URL", "https://docs.google.com/spreadsheets/d/1izgAARm5lHWffa91tlJccQGWy872_a05CUpmtAlMz-w/edit?usp=sharing")
    CREDENTIALS_JSON = os.getenv("CREDENTIALS_JSON", "credentials.json")

    if not os.path.exists(CREDENTIALS_JSON):
        print(f"Erro: '{CREDENTIALS_JSON}' não encontrado.")
        print("Adicione o credentials.json da Service Account na raiz do projeto.")
        return

    if not os.path.exists(file_path):
        print(f"Erro: arquivo '{file_path}' não encontrado.")
        return

    try:
        processor = GrowthProcessor()
        analyzer  = GrowthAnalyzer()
        logger    = SheetLogger(CREDENTIALS_JSON, SPREADSHEET_URL)

        # 1. Processar CSV — retorna summary + avisos de dados
        summary, avisos_dados = processor.process_data(file_path)

        # 2. Decidir vencedor — avisos de dados entram junto com alertas de negócio
        decision_text, metrics_text, alertas = analyzer.decide(summary, file_name, avisos_dados)

        # 3. Gerar relatório HTML
        report_path = salvar_relatorio(file_name, summary, decision_text, alertas)

        # 4. Gravar no Sheets
        logger.log_test_result(
            test_name=file_name,
            description=f"Análise do arquivo {file_name}",
            metrics_text=metrics_text,
            decision=decision_text,
            alertas=alertas,
        )

        print(f"✓ {file_name} processado.")
        print(f"  Relatório : {report_path}")
        if alertas:
            for a in alertas:
                print(f"  {a}")
        print(f"  Decisão   : {decision_text}")

    except ValueError as e:
        print(f"Erro de validação: {e}")
    except Exception:
        print(f"Erro ao processar {file_name}:")
        traceback.print_exc()


if __name__ == "__main__":
    main()