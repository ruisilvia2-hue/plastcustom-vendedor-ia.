"""Interpreta os dados explicitamente selecionados no configurador público.
Não lê links, não executa comandos e não confia em preços/minimos vindos do cliente.
"""
import re

HEADER = "Olá, Plastcustom! Gostaria de orientação para meu pedido pelo configurador do site."
MODELS = {"Sacola Camiseta", "Sacola Vazada", "Saco Impresso Solda Fundo", "Saco com Aba"}
MATERIALS = {"Virgem BD", "Virgem AD", "Reciclado Cor", "Reciclado Sem Cor", "Polipropileno (PP)"}
COLORS = {"Branca", "Preta", "Azul", "Vermelha", "Verde", "Amarela", "Laranja", "Cinza", "Transparente", "Natural"}

def parse_site_quote(message):
    if not isinstance(message, str) or not message.startswith(HEADER + "\n"):
        return None
    # Only structured fields before free-text observations; duplicate fields are ambiguous.
    values = {}
    for line in message.splitlines()[1:]:
        if line.startswith("Personalização/aplicação:"):
            break
        key, sep, value = line.partition(": ")
        if sep and key in {"Modelo", "Tamanho", "Espessura", "Material", "Cor da embalagem", "Cores de impressão", "Impressão", "Quantidade"}:
            if key in values:
                return None
            values[key] = value.strip()
    item = {}
    model = values.get("Modelo")
    if model in MODELS:
        item["produto"] = model
    else:
        return None
    size = re.fullmatch(r"(\d{1,3}(?:[.,]\d{1,2})?)\s*[x×]\s*(\d{1,3}(?:[.,]\d{1,2})?)\s*cm", values.get("Tamanho", ""))
    if size:
        w,h = (float(n.replace(",", ".")) for n in size.groups())
        if 0 < w <= 200 and 0 < h <= 200:
            item.update(largura=w, altura=h)
    esp = re.fullmatch(r"0[.,](\d{3})\s*mm", values.get("Espessura", ""))
    if esp:
        n = int(esp.group(1))
        if (3 <= n <= 9 if model == "Sacola Camiseta" else 4 <= n <= 14):
            item["espessura"] = n / 1000
    if values.get("Material") in MATERIALS:
        item["material"] = values["Material"]
    if values.get("Cor da embalagem") in COLORS:
        item["cor_produto"] = values["Cor da embalagem"]
    cores = values.get("Cores de impressão", "")
    if cores in "0123456" and len(cores) == 1:
        item["cores_n"] = int(cores)
        if cores == "0":
            item["impressao"] = "FRENTE"
    side = {"Somente frente": "FRENTE", "Frente e verso": "FRENTE_VERSO"}.get(values.get("Impressão"))
    if side and item.get("cores_n", 0) > 0:
        item["impressao"] = side
    qty = re.fullmatch(r"(\d{1,9})\s+unidades", values.get("Quantidade", ""))
    if qty and 0 < int(qty.group(1)) <= 100000000:
        item["milheiros"] = int(qty.group(1)) / 1000
    return item
