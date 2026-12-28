import os
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pypdf import PdfReader

itens = []


def parse_float(val_str):
  if not val_str:
    return 0.0
  clean = val_str.strip().replace('.', '').replace(',', '.')
  return float(clean)


def carregar_pdf_duimp():
  filepath = filedialog.askopenfilename(
      title='Selecione o Extrato da DUIMP (PDF)',
      filetypes=[('Arquivos PDF', '*.pdf')],
  )
  if not filepath:
    return

  try:
    reader = PdfReader(filepath)
    text = '\n'.join([page.extract_text() or '' for page in reader.pages])

    # 1. Cabeçalho
    duimp_m = re.search(
        r'Extrato da Duimp\s+([\w\d\-]+)\s*/\s*Vers[ãa]o\s*(\d+)', text
    )
    if duimp_m:
      ent_duimp.delete(0, tk.END)
      ent_duimp.insert(0, duimp_m.group(1).replace('-', ''))
      ent_versao.delete(0, tk.END)
      ent_versao.insert(0, str(int(duimp_m.group(2))))

    dt_reg_m = re.search(
        r'(\d{2}/\d{2}/\d{4}),\s*(\d{2}:\d{2})\s*Declaração', text
    )
    dt_str = (
        f'{dt_reg_m.group(1)} {dt_reg_m.group(2)}:00'
        if dt_reg_m
        else '03/09/2026 17:50:00'
    )
    ent_dt_xml.delete(0, tk.END)
    ent_dt_xml.insert(0, dt_str)
    ent_dt_duimp.delete(0, tk.END)
    ent_dt_duimp.insert(0, dt_str)

    cotacao_m = re.search(r'DOLAR DOS EUA\s+([\d\,]+)', text)
    cotacao = parse_float(cotacao_m.group(1)) if cotacao_m else 5.1273
    ent_cotacao.delete(0, tk.END)
    ent_cotacao.insert(0, f'{cotacao:.4f}')

    fob_m = re.search(r'FOB\.* BRL\s+([\d\.\,]+)\s+US\$\s+([\d\.\,]+)', text)
    if fob_m:
      ent_fob_brl.delete(0, tk.END)
      ent_fob_brl.insert(0, fob_m.group(1))
      ent_fob_usd.delete(0, tk.END)
      ent_fob_usd.insert(0, fob_m.group(2))

    frete_m = re.search(
        r'Frete Intl\.*\s*BRL\s+([\d\.\,]+)\s+US\$\s+([\d\.\,]+)', text
    )
    frete_usd = parse_float(frete_m.group(2)) if frete_m else 0.0

    cif_m = re.search(r'Vr\.Aduaneiro BRL\s+([\d\.\,]+)', text)
    if cif_m:
      ent_cif_brl.delete(0, tk.END)
      ent_cif_brl.insert(0, cif_m.group(1))

    afrmm_m = re.search(r'M\.Mercante\.* R\$\s+([\d\.\,]+)', text)
    if afrmm_m:
      ent_afrmm.delete(0, tk.END)
      ent_afrmm.insert(0, afrmm_m.group(1))

    siscomex_m = re.search(
        r'Taxa de Utilizacao do Siscomex\.*R\$\s+([\d\.\,]+)', text
    )
    if siscomex_m:
      ent_siscomex.delete(0, tk.END)
      ent_siscomex.insert(0, siscomex_m.group(1))

    ii_m = re.search(r'Imposto de Importacao\.*R\$\s+([\d\.\,]+)', text)
    if ii_m:
      ent_ii_tot.delete(0, tk.END)
      ent_ii_tot.insert(0, ii_m.group(1))

    pis_m = re.search(r'PIS/PASEP\s*\.*R\$\s+([\d\.\,]+)', text)
    if pis_m:
      ent_pis_tot.delete(0, tk.END)
      ent_pis_tot.insert(0, pis_m.group(1))

    cofins_m = re.search(r'COFINS\.*R\$\s+([\d\.\,]+)', text)
    if cofins_m:
      ent_cofins_tot.delete(0, tk.END)
      ent_cofins_tot.insert(0, cofins_m.group(1))

    peso_b_m = re.search(r'Peso Bruto \(kg\):\s*([\d\.\,]+)', text)
    peso_bruto_tot = parse_float(peso_b_m.group(1)) if peso_b_m else 0.0

    peso_l_m = re.search(r'Peso Líquido \(kg\):\s*([\d\.\,]+)', text)
    peso_liq_tot = parse_float(peso_l_m.group(1)) if peso_l_m else 0.0

    # 2. Itens
    itens.clear()
    for row in tree.get_children():
      tree.delete(row)

    parts = re.split(r'Extrato da Duimp.*?Item\s+(\d+)', text)
    if len(parts) > 1:
      total_itens = (len(parts) - 1) // 2
      # Frete em USD por KG
      frete_por_kg = frete_usd / peso_liq_tot if peso_liq_tot > 0 else 0.0

      for idx in range(1, len(parts), 2):
        num_item = int(parts[idx])
        body = parts[idx + 1]

        # Código e descrição
        prod_m = re.search(r'Código do produto:\s*(\d+)\s*-\s*(.*?)\n', body)
        cod = prod_m.group(1) if prod_m else str(num_item)
        desc_curta = (
            prod_m.group(2).strip()
            if prod_m
            else f'PRODUTO ITEM {num_item:04d}'
        )

        ncm_m = re.search(r'NCM:\s*([\d\.]+)', body)
        ncm = ncm_m.group(1).replace('.', '') if ncm_m else '60024020'

        qtd_m = re.search(
            r'Quantidade na unidade comercializada:\s*([\d\.\,]+)', body
        )
        qtd = parse_float(qtd_m.group(1)) if qtd_m else 0.0

        v_unit_fob_m = re.search(
            r'Valor unitário na condição de venda:\s*([\d\.\,]+)', body
        )
        v_unit_fob = (
            parse_float(v_unit_fob_m.group(1)) if v_unit_fob_m else 0.0
        )

        fob_item_m = re.search(
            r'Valor total na condição de venda:\s*([\d\.\,]+)', body
        )
        fob_item = parse_float(fob_item_m.group(1)) if fob_item_m else 0.0

        peso_liq_item_m = re.search(r'Peso líquido \(kg\):\s*([\d\.\,]+)', body)
        peso_liq_item = (
            parse_float(peso_liq_item_m.group(1)) if peso_liq_item_m else qtd
        )

        # Rateio do Peso Bruto
        peso_bruto_item = (
            peso_bruto_tot * (peso_liq_item / peso_liq_tot)
            if peso_liq_tot > 0
            else peso_liq_item
        )

        # Unitário em Dólar = FOB unitário + Frete USD por kg
        v_unit_dolar = v_unit_fob + frete_por_kg

        exp_m = re.search(
            r'Código do Exportador Estrangeiro:\s*.*?-\s*(.*?)\n', body
        )
        exp = exp_m.group(1).strip() if exp_m else 'TRINITY SATYA LIMITED'

        item_data = {
            'num_item': num_item,
            'codigo': cod,
            'descricao': desc_curta,
            'ncm': ncm,
            'unidade': 'KG',
            'quantidade': qtd,
            'peso_bruto': peso_bruto_item,
            'peso_liquido': peso_liq_item,
            'v_unit_dolar': v_unit_dolar,
            'fob_usd': fob_item,
            'aliq_pis': 2.10,
            'aliq_cofins': 10.25,
            'aliq_ii': 26.00,
            'exportador': exp,
            'fabricante': '',
        }
        itens.append(item_data)
        tree.insert(
            '',
            'end',
            values=(
                num_item,
                cod,
                f'{qtd:.2f} KG',
                f'{v_unit_dolar:.4f}',
                f'{peso_bruto_item:.2f}',
            ),
        )

    lbl_status.config(
        text=(
            f'PDF Carregado: {os.path.basename(filepath)} ({len(itens)} itens)'
        ),
        fg='green',
    )
    messagebox.showinfo(
        'Sucesso',
        f'DUIMP carregada com {len(itens)} itens!\nCálculos de pesos, frete e'
        ' rateio prontos.',
    )

  except Exception as e:
    messagebox.showerror('Erro', f'Falha ao ler PDF: {str(e)}')


def gerar_xml():
  try:
    if not itens:
      messagebox.showwarning('Aviso', 'Nenhum item carregado.')
      return

    duimp = ent_duimp.get().strip()
    versao = ent_versao.get().strip()
    dt_xml = ent_dt_xml.get().strip()
    dt_duimp = ent_dt_duimp.get().strip()
    dt_desemb = ent_dt_desemb.get().strip()
    uf = ent_uf.get().strip().upper()
    local = ent_local.get().strip().upper()

    cotacao = float(ent_cotacao.get().replace(',', '.'))
    afrmm = parse_float(ent_afrmm.get())
    siscomex = parse_float(ent_siscomex.get())

    fob_usd_tot = parse_float(ent_fob_usd.get())
    fob_brl_tot = parse_float(ent_fob_brl.get())
    cif_brl_tot = parse_float(ent_cif_brl.get())

    ii_tot = parse_float(ent_ii_tot.get())
    pis_tot = parse_float(ent_pis_tot.get())
    cofins_tot = parse_float(ent_cofins_tot.get())

    # Cálculo dos impostos proporcionais por item
    soma_pis = 0.0
    soma_cofins = 0.0
    soma_ii = 0.0

    produtos_xml = []
    total_itens = len(itens)

    for i, it in enumerate(itens):
      # Base em R$ do item
      bc_item_brl = it['quantidade'] * it['v_unit_dolar'] * cotacao

      if i < total_itens - 1:
        v_pis = round(bc_item_brl * (it['aliq_pis'] / 100.0), 2)
        v_cofins = round(bc_item_brl * (it['aliq_cofins'] / 100.0), 2)
        v_ii = round(bc_item_brl * (it['aliq_ii'] / 100.0), 2)

        soma_pis += v_pis
        soma_cofins += v_cofins
        soma_ii += v_ii
      else:
        # Último item ajusta os centavos de arredondamento
        v_pis = round(pis_tot - soma_pis, 2)
        v_cofins = round(cofins_tot - soma_cofins, 2)
        v_ii = round(ii_tot - soma_ii, 2)

      prod_bloco = f"""    <ITEM IT="{it['num_item']}">
      <NUMEROADICAO>001</NUMEROADICAO>
      <NUMEROITEM>{it['num_item']:04d}</NUMEROITEM>
      <CODIGO>{it['codigo']}</CODIGO>
      <DESCRICAO>{it['descricao']}</DESCRICAO>
      <DESCRICAOCOMPLEMENTAR/>
      <NCM>{it['ncm']}</NCM>
      <UNIDADE>{it['unidade']}</UNIDADE>
      <QUANTIDADE>{it['quantidade']:.5f}</QUANTIDADE>
      <PESO_BRUTO>{it['peso_bruto']:.6f}</PESO_BRUTO>
      <PESO_LIQUIDO>{it['peso_liquido']:.6f}</PESO_LIQUIDO>
      <VALORUNITARIODOLAR>{it['v_unit_dolar']:.10f}</VALORUNITARIODOLAR>
      <ALIQUOTAPIS>{it['aliq_pis']:.2f}</ALIQUOTAPIS>
      <ALIQUOTAPISREDUZIDA>0.00</ALIQUOTAPISREDUZIDA>
      <VALORPIS>{v_pis:.2f}</VALORPIS>
      <ALIQUOTACOFINS>{it['aliq_cofins']:.2f}</ALIQUOTACOFINS>
      <ALIQUOTACOFINSREDUZIDA>0.00</ALIQUOTACOFINSREDUZIDA>
      <VALORCOFINS>{v_cofins:.2f}</VALORCOFINS>
      <ALIQUOTAIPI>0.00</ALIQUOTAIPI>
      <VALORIPI>0.00</VALORIPI>
      <ALIQUOTAII>{it['aliq_ii']:.2f}</ALIQUOTAII>
      <VALORII>{v_ii:.2f}</VALORII>
      <EXPORTADOR>{it['exportador']}</EXPORTADOR>
      <FABRICANTE/>
    </ITEM>"""
      produtos_xml.append(prod_bloco)

    xml_final = f"""<?xml version="1.0" encoding="UTF-8"?>
<DUIMP>
  <NUMERODUIMP>{duimp}</NUMERODUIMP>
  <VERSAODUIMP>{versao}</VERSAODUIMP>
  <DATAXML>{dt_xml}</DATAXML>
  <DATADUIMP>{dt_duimp}</DATADUIMP>
  <DATADOLAR>{dt_duimp}</DATADOLAR>
  <DATADESEMBARACO>{dt_desemb}</DATADESEMBARACO>
  <UFDESEMBARACO>{uf}</UFDESEMBARACO>
  <LOCALDESEMBARACO>{local}</LOCALDESEMBARACO>
  <COTACAODOLAR>{cotacao:.4f}</COTACAODOLAR>
  <TAXASISCOMEX>{siscomex:.4f}</TAXASISCOMEX>
  <DESPESASADUANEIRAS>{afrmm:.4f}</DESPESASADUANEIRAS>
  <FRETE>0.0000</FRETE>
  <SEGURO>0.0000</SEGURO>
  <IPI>0.0000</IPI>
  <PIS>{pis_tot:.4f}</PIS>
  <COFINS>{cofins_tot:.4f}</COFINS>
  <II>{ii_tot:.4f}</II>
  <ICMS>0.0000</ICMS>
  <TOTALMATERIAISDOLAR>{fob_usd_tot:.4f}</TOTALMATERIAISDOLAR>
  <TOTALMATERIAISREAIS>{fob_brl_tot:.4f}</TOTALMATERIAISREAIS>
  <TOTALMATERIAISCIF>{cif_brl_tot:.4f}</TOTALMATERIAISCIF>
  <INFOCOMPLEMENTARES/>
  <PRODUTOS>
{chr(10).join(produtos_xml)}
  </PRODUTOS>
</DUIMP>"""

    salvar = filedialog.asksaveasfilename(
        defaultextension='.xml',
        filetypes=[('XML', '*.xml')],
        initialfile=f'DUIMP_{duimp}.xml',
    )
    if salvar:
      with open(salvar, 'w', encoding='utf-8') as f:
        f.write(xml_final)
      messagebox.showinfo(
          'Sucesso',
          f'Arquivo XML com {len(itens)} itens e rateio proporcional gerado com'
          ' sucesso!',
      )

  except Exception as e:
    messagebox.showerror('Erro', f'Falha ao gerar XML: {str(e)}')


# Interface
app = tk.Tk()
app.title('Gerador DUIMP Automático (1 ou Vários Itens)')
app.geometry('650x760')

frame_top = ttk.Frame(app)
frame_top.pack(fill='x', padx=10, pady=8)

btn_pdf = tk.Button(
    frame_top,
    text='📄 CARREGAR EXTRATO DUIMP (PDF)',
    command=carregar_pdf_duimp,
    bg='#28a745',
    fg='white',
    font=('Arial', 10, 'bold'),
    height=2,
)
btn_pdf.pack(fill='x')

lbl_status = tk.Label(
    frame_top,
    text='Selecione o Extrato DUIMP em PDF...',
    fg='gray',
    font=('Arial', 8, 'italic'),
)
lbl_status.pack(pady=2)

notebook = ttk.Notebook(app)
notebook.pack(fill='both', expand=True, padx=10, pady=5)

tab1 = ttk.Frame(notebook)
notebook.add(tab1, text='Dados da DUIMP')


def add_f(parent, lbl, default=''):
  r = ttk.Frame(parent)
  r.pack(fill='x', padx=10, pady=2)
  ttk.Label(r, text=lbl, width=28, anchor='w').pack(side='left')
  e = ttk.Entry(r)
  e.pack(side='right', expand=True, fill='x')
  if default:
    e.insert(0, default)
  return e


ent_duimp = add_f(tab1, 'Nº DUIMP:')
ent_versao = add_f(tab1, 'Versão:', '1')
ent_dt_xml = add_f(tab1, 'Data/Hora XML:')
ent_dt_duimp = add_f(tab1, 'Data/Hora DUIMP:')
ent_dt_desemb = add_f(tab1, 'Data/Hora Desembaraço:', '')
ent_uf = add_f(tab1, 'UF Desembaraço:', 'SP')
ent_local = add_f(tab1, 'Local Desembaraço:', 'PORTO DE SANTOS')
ent_cotacao = add_f(tab1, 'Cotação Dólar:')
ent_afrmm = add_f(tab1, 'AFRMM / Despesas Aduaneiras:')
ent_siscomex = add_f(tab1, 'Taxa Siscomex:', '154.23')
ent_fob_usd = add_f(tab1, 'FOB Total (US$):')
ent_fob_brl = add_f(tab1, 'FOB Total (R$):')
ent_cif_brl = add_f(tab1, 'Total CIF Aduaneiro (R$):')
ent_ii_tot = add_f(tab1, 'Total II (R$):')
ent_pis_tot = add_f(tab1, 'Total PIS (R$):')
ent_cofins_tot = add_f(tab1, 'Total COFINS (R$):')

tab2 = ttk.Frame(notebook)
notebook.add(tab2, text='Itens e Rateio Proporcional')

cols = ('item', 'cod', 'qtd', 'unit_usd', 'peso_bruto')
tree = ttk.Treeview(tab2, columns=cols, show='headings', height=8)
tree.heading('item', text='Item')
tree.heading('cod', text='Cód.')
tree.heading('qtd', text='Qtd')
tree.heading('unit_usd', text='Unit. USD (c/ Frete)')
tree.heading('peso_bruto', text='Peso Bruto')
tree.column('item', width=40)
tree.column('cod', width=60)
tree.column('qtd', width=90)
tree.column('unit_usd', width=130)
tree.column('peso_bruto', width=100)
tree.pack(fill='both', expand=True, padx=10, pady=10)

btn_gerar = tk.Button(
    app,
    text='GERAR XML DA DUIMP',
    command=gerar_xml,
    bg='#007acc',
    fg='white',
    font=('Arial', 11, 'bold'),
    height=2,
)
btn_gerar.pack(fill='x', padx=15, pady=8)

app.mainloop()