class GrowthAnalyzer:
    """
    Lógica de decisão do teste A/B baseada em regras de negócio do Méliuz.
    Critérios em ordem de prioridade:
      1. Lucro líquido (comissão - cashback)
      2. ROI de cashback (vendas / cashback)
      3. Margem sobre comissão
    """

    def decide(self, summary, file_name):
        alertas = []

        # Detecta grupos com problemas
        grupos_prejuizo = summary[summary['lucro_liquido'] < 0]['Grupos de usuários'].tolist()
        grupos_zero = summary[summary['lucro_liquido'] == 0]['Grupos de usuários'].tolist()

        if grupos_prejuizo:
            nomes = ', '.join(grupos_prejuizo)
            alertas.append(f"⚠ PREJUIZO: {nomes} apresenta lucro negativo (cashback > comissão).")
        if grupos_zero:
            nomes = ', '.join(grupos_zero)
            alertas.append(f"⚠ ATENCAO: {nomes} tem lucro zero (cashback = comissão, sem retorno ao Méliuz).")

        lucrativos = summary[summary['lucro_liquido'] > 0]

        if lucrativos.empty:
            # Nenhum grupo lucrativo — minimiza o prejuízo
            vencedor = summary.loc[summary['lucro_liquido'].idxmax()]
            alertas.append("⚠ CRITICO: Nenhum grupo é lucrativo. Recomenda-se revisão da estrutura de cashback antes de escalar.")
        else:
            vencedor = lucrativos.loc[lucrativos['lucro_liquido'].idxmax()]

        grupo  = vencedor['Grupos de usuários']
        lucro  = vencedor['lucro_liquido']
        roi    = vencedor['roi_cashback']
        margem = vencedor['margem_lucro_pct']

        decision_text = (
            f"Escalar {grupo}. "
            f"Maior lucro líquido (R$ {lucro:,.0f}), "
            f"ROI cashback {roi:.1f}x e margem {margem:.1f}%."
        )

        # Monta texto de métricas com indicadores visuais por grupo
        metrics_lines = []
        for _, row in summary.iterrows():
            g_lucro = row['lucro_liquido']
            if g_lucro < 0:
                flag = "  [PREJUIZO]"
            elif g_lucro == 0:
                flag = "  [SEM RETORNO]"
            else:
                flag = ""
            winner_flag = "  ← VENCEDOR" if row['Grupos de usuários'] == grupo else ""
            metrics_lines.append(
                f"{row['Grupos de usuários']}{winner_flag}{flag}\n"
                f"  Lucro Líquido : R$ {g_lucro:>12,.0f}\n"
                f"  ROI Cashback  : {row['roi_cashback']:>8.1f}x\n"
                f"  Margem        : {row['margem_lucro_pct']:>8.1f}%\n"
                f"  Compradores   : {int(row['compradores']):>8,}\n"
                f"  GMV           : R$ {row['vendas totais']:>12,.0f}"
            )

        metrics_text = "\n\n".join(metrics_lines)

        return decision_text, metrics_text, alertas