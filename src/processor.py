import pandas as pd
import re


class GrowthProcessor:
    def __init__(self):
        self.money_cols = ['comissão', 'cashback', 'vendas totais']

    def _clean_currency(self, value):
        if pd.isna(value) or value == '':
            return 0.0
        return float(re.sub(r'[R\$\.\s]', '', str(value)))

    def process_data(self, file_path):
        df = pd.read_csv(file_path)

        for col in self.money_cols:
            df[col] = df[col].apply(self._clean_currency)

        summary = df.groupby('Grupos de usuários').agg({
            'compradores': 'sum',
            'comissão': 'sum',
            'cashback': 'sum',
            'vendas totais': 'sum'
        }).reset_index()

        summary['lucro_liquido']    = summary['comissão'] - summary['cashback']
        summary['roi_cashback']     = (summary['vendas totais'] / summary['cashback']).round(2)
        summary['margem_lucro_pct'] = (summary['lucro_liquido'] / summary['comissão'] * 100).round(1)

        return summary