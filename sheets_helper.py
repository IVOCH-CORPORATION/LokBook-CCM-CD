import gspread
import streamlit as st
from google.oauth2.service_account import Credentials

SHEET_HEADERS = [
    "Data",
    "viatura",
    "condutor",
    "odometro_inicial_km",
    "odometro_final_km",
    "distancia_km",
    "litros",
    "preco_por_litro_mzn",
    "custo_total_mzn",
    "posto",
    "observacoes",
]


def get_creds():
    import json
    import re

    if "GOOGLE_SERVICE_ACCOUNT_JSON" not in st.secrets:
        raise RuntimeError(
            "Falta o secret GOOGLE_SERVICE_ACCOUNT_JSON nas configurações."
        )

    raw = st.secrets["GOOGLE_SERVICE_ACCOUNT_JSON"]

    # Pode vir como dict (Streamlit Cloud) ou string (TOML local)
    if isinstance(raw, dict):
        info = raw
    else:
        s = str(raw)
        try:
            info = json.loads(s)
        except Exception:
            # Corrige caso a private_key tenha quebras de linha reais
            # Transforma o bloco da private_key para usar '\n'
            s_fixed = re.sub(
                r'("private_key"\s*:\s*")(.+?)(")',
                lambda m: m.group(1)
                + m.group(2).replace("\r\n", "\n").replace("\n", r"\n")
                + m.group(3),
                s,
                flags=re.DOTALL,
            )
            info = json.loads(s_fixed)

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    return Credentials.from_service_account_info(info, scopes=scopes)


def get_sheet(sheet_id: str, worksheet_title: str = "Registos"):
    creds = get_creds()
    client = gspread.authorize(creds)
    sh = client.open_by_key(sheet_id)
    try:
        ws = sh.worksheet(worksheet_title)
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title=worksheet_title, rows=1000, cols=len(SHEET_HEADERS))
        ws.append_row(SHEET_HEADERS)
    return ws


def append_row_if_headers(ws, row):
    """
    Garante que a primeira linha contenha os cabeçalhos esperados.
    - Não apaga dados da primeira linha.
    - Aceita variações de maiúsculas/minúsculas.
    - Se faltar alguma coluna, completa.
    """
    # lê a primeira linha (cabeçalho atual)
    first_row = ws.row_values(1)

    # normaliza para comparar sem diferenciar maiúsculas/minúsculas
    normalized_current = [h.strip().lower() for h in first_row]
    normalized_expected = [h.strip().lower() for h in SHEET_HEADERS]

    if normalized_current != normalized_expected:
        # Se for menor, completa colunas faltantes
        if len(normalized_current) < len(normalized_expected):
            ws.update(
                f"A1:{chr(ord('A') + len(normalized_expected) - 1)}1", [SHEET_HEADERS]
            )
        else:
            # Atualiza só os nomes de cabeçalho que não batem
            corrected = []
            for i, expected in enumerate(SHEET_HEADERS):
                if i < len(first_row):
                    if first_row[i].strip().lower() != expected.lower():
                        corrected.append(expected)
                    else:
                        corrected.append(first_row[i])  # mantém como está
                else:
                    corrected.append(expected)
            ws.update(f"A1:{chr(ord('A') + len(corrected) - 1)}1", [corrected])

    # finalmente, insere o novo registo
    ws.append_row(row)
