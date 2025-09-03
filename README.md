# Mileage & Fuel Logger (Python + Streamlit + Google Sheets)

Registe quilometragem e combustível a partir do **telemóvel** (navegador) — os dados ficam numa **planilha do Google Sheets**.

## 🧰 O que está incluído
- `streamlit_app.py`: interface móvel (formulário) para inserir dados
- `sheets_helper.py`: ligação ao Google Sheets (gspread + service account)
- `requirements.txt`: dependências
- `.streamlit/secrets.toml`: **modelo** para guardar credenciais e ID da planilha com segurança

## ✅ Passo a passo (10–15 min)
1. **Crie um projeto** no [Google Cloud Console] e **ative a Google Sheets API** e a **Google Drive API**.
2. **Crie uma Service Account** e gere uma **chave JSON**.
3. **Abra a planilha** no Google Sheets (ou crie uma nova) e **copie o ID** (trecho entre `/d/` e `/edit` na URL).
4. **Compartilhe a planilha** com o **e-mail da Service Account** com permissão de **Editor**.
5. **Coloque os segredos**:
   - Se for usar **Streamlit Cloud**: em *App → Settings → Secrets* crie duas entradas:
     - `GOOGLE_SERVICE_ACCOUNT_JSON` → cole o **conteúdo** do seu JSON de credenciais (todo o texto)
     - `GOOGLE_SHEET_ID` → cole o ID da sua planilha
   - Local (desenvolvimento): edite `.streamlit/secrets.toml` com os mesmos campos.
6. **Instale e rode localmente**:
   ```bash
   pip install -r requirements.txt
   streamlit run streamlit_app.py
   ```
7. **Acesse pelo telemóvel**: se estiver no mesmo Wi‑Fi, abra o IP do seu computador com a porta do Streamlit (por padrão `8501`), ou faça deploy no **Streamlit Cloud** e use o link.

## 🧾 Estrutura da planilha
A aba **Registos** terá (ou criará) este cabeçalho:
```
data | viatura | condutor | odometro_inicial_km | odometro_final_km | distancia_km | litros | preco_por_litro_mzn | custo_total_mzn | posto | observacoes
```
- O app calcula **distância (km)**, **custo total (MZN)** e **eficiência (km/L)** (mostrado no resumo após salvar).

## 🔐 Segurança
- Nunca exponha o JSON de credenciais publicamente.
- Em produção, use **Secrets** do Streamlit (ou variáveis de ambiente) — já suportado neste projeto.

## 🧩 Personalizações fáceis
- Adicione campos (ex.: centro de custo, projeto, matrícula) — basta ajustar `SHEET_HEADERS` e o formulário.
- Crie relatórios e gráficos diretamente no Google Sheets (Dashboard, Tabela Dinâmica).

Boa utilização! 🚗