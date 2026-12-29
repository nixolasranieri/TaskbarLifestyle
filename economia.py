"""Preços dinâmicos e venda de itens."""

import storage
from config import MOEDAS_INICIAIS

# A cada tantas moedas acumuladas acima do saldo inicial, o preço sobe 100%
MOEDAS_POR_100_POR_CENTO = 20000


def inflacao(moedas):
    """Multiplicador dos preços: 1.0 até o saldo inicial, depois cresce junto."""
    return 1 + max(0, moedas - MOEDAS_INICIAIS) / MOEDAS_POR_100_POR_CENTO


def preco_atual(preco_de_tabela, moedas):
    return int(round(preco_de_tabela * inflacao(moedas), -1))


def valor_de_venda(personagem, cat, item_id, preco_de_tabela):
    """Metade do que foi pago. Sem registro (save antigo), metade da tabela."""
    pago = personagem.get("pago", {}).get(cat, {}).get(item_id, preco_de_tabela)
    return pago // 2


def vender(personagem, cat, item_id, preco_de_tabela):
    """Vende um item que não está em uso e devolve quanto entrou."""
    lista = personagem.get("desbloqueados", {}).get(cat, [])
    if item_id not in lista or personagem.get(cat) == item_id:
        return 0
    valor = valor_de_venda(personagem, cat, item_id, preco_de_tabela)
    lista.remove(item_id)
    personagem.get("pago", {}).get(cat, {}).pop(item_id, None)
    personagem["moedas"] += valor
    storage.salvar(personagem)
    return valor
