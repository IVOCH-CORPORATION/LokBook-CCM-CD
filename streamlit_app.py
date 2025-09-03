import datetime

import streamlit as st
from sheets_helper import append_row_if_headers, get_sheet

st.set_page_config(page_title="LogBook CCM-CD", page_icon="⛽", layout="centered")

st.title("⛽ LogBook CCM-CD")
st.caption("""
           - Desenvolvido para facilitar o registro e cotrole de kilometragem e abastecimento de Viaturas do **CCM-CD**.
           - Registre kilometragem, Combustível e Custos — **Optimizado para telemóvel**.""")

with st.expander("Configuração (apenas primeira vez)", expanded=False):
    st.markdown("""
    1. **Crie/abra** uma planilha no Google Sheets e copie o **ID** (o trecho entre `/d/` e `/edit` na URL).
    2. **Cole** o ID abaixo. O app criará o cabeçalho automaticamente na primeira gravação.
    """)
    default_sheet_id = st.secrets.get("GOOGLE_SHEET_ID", "")
    sheet_id = st.text_input(
        "Google Sheet ID",
        value=default_sheet_id,
        type="default",
        placeholder="ex: 1AbCDeF...",
    )

if not sheet_id:
    st.info("👉 Cole o **Google Sheet ID** em *Configuração* para começar.")
    st.stop()

sheet = get_sheet(sheet_id=sheet_id, worksheet_title="Registos")

with st.form("fuel_form"):
    st.subheader("Novo registo")
    col1, col2 = st.columns(2)
    with col1:
        date = st.date_input("Data", value=datetime.date.today())
        vehicle = st.text_input("Viatura (ex: AAZ-123)", max_chars=30)
        driver = st.text_input("Condutor", max_chars=50)
        station = st.text_input("Posto de abastecimento (opcional)", max_chars=60)
    with col2:
        odo_start = st.number_input(
            "Odómetro inicial (km)", min_value=0, step=1, format="%d"
        )
        odo_end = st.number_input(
            "Odómetro final (km)", min_value=0, step=1, format="%d"
        )
        fuel_liters = st.number_input(
            "Litros abastecidos", min_value=0.0, step=0.1, format="%.2f"
        )
        price_per_liter = st.number_input(
            "Preço por litro (MZN)", min_value=0.0, step=0.1, format="%.2f"
        )

    notes = st.text_area(
        "Observações (opcional)",
        max_chars=300,
        placeholder="Ex.: viagem Pemba → Chiúre, rota A1",
    )

    submitted = st.form_submit_button("Salvar registo")

    if submitted:
        # validações simples
        errors = []
        if not vehicle:
            errors.append("Informe a viatura.")
        if odo_end and odo_start and (odo_end < odo_start):
            errors.append("Odómetro final não pode ser menor que o inicial.")
        if fuel_liters == 0:
            errors.append(
                "Informe litros abastecidos (pode estimar 0.01 se não aplicável)."
            )

        if errors:
            for e in errors:
                st.error(e)
        else:
            distance = (odo_end - odo_start) if (odo_end and odo_start) else None
            total_cost = (
                (fuel_liters * price_per_liter)
                if (fuel_liters and price_per_liter)
                else None
            )
            efficiency = (
                (distance / fuel_liters)
                if (distance is not None and fuel_liters > 0)
                else None
            )

            row = [
                date.strftime("%Y-%m-%d"),
                vehicle.upper().strip(),
                driver.strip(),
                odo_start if odo_start else "",
                odo_end if odo_end else "",
                distance if distance is not None else "",
                fuel_liters if fuel_liters else "",
                price_per_liter if price_per_liter else "",
                total_cost if total_cost is not None else "",
                station.strip(),
                notes.strip(),
            ]

            # Garante cabeçalho e grava
            append_row_if_headers(sheet, row)

            st.success("Registo salvo com sucesso!")
            with st.expander("Resumo calculado"):
                st.write(
                    {
                        "Distância (km)": distance,
                        "Eficiência (km/L)": round(efficiency, 2)
                        if efficiency
                        else None,
                        "Custo total (MZN)": round(total_cost, 2)
                        if total_cost
                        else None,
                    }
                )

st.divider()
st.subheader("Dicas & Assistência técnica")
st.markdown("""
- Use o **ícone Compartilhar** da planilha para dar acesso **Editor** ao e-mail do *service account*.
- Exportações e relatórios podem ser feitos direto do Google Sheets (gráficos, filtros, Tabela Dinâmica).
- Quaisquer erros com a **PLATAFORMA**, contacte `875792605` ou `845455663` para **Assistência**.
""")

# Rodapé com ano automático
current_year = datetime.date.today().year
st.markdown(
    f"<div style='text-align: center; color: gray; font-size: 12px;'>"
    f"© {current_year} IVOCH CORPORATION — Todos os direitos reservados."
    f"</div>",
    unsafe_allow_html=True,
)
