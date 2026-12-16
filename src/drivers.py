"""Turn a 1-2 star review into one complaint driver, so complaints can be counted
like support tickets. Review comments are in Portuguese.

First version used single keywords and broke in two ways:
  - "prazo" (deadline) tagged "chegou antes do prazo" (arrived BEFORE the deadline) as a late complaint
  - "recebi" (I received) matched both "recebi errado" and "nao recebi" (didn't receive)
  - "cade" (where is it?) matched inside "cadeira" (chair)
  - "falta" (missing) matched "falta de respeito" (lack of respect)
So the rules below match phrases, and only bad reviews (1-2 stars) are classified.
"""
import re
import unicodedata

WRONG = (r"errad|diferente d|outro produto|produto trocado|nao e o (que|produto)|da foto|pirata|falsificad|nao e original"
         r"|(enviaram|mandaram|entregaram) (o|a|outr)|nao era o (mesmo|produto|da)|(recebi|veio) outr")
MISSING = (r"faltando|faltou|faltaram|falta(m)? (o|a|os|as|um|uma|\d|peca|item|produto)|incomplet|veio so|(so|apenas|somente) (veio|recebi|chegou|chegaram|recebemos)"
           r"|(recebi|chegou|chegaram|veio|recebemos) (so|apenas|somente)")
DAMAGED = r"quebrad|danificad|amassad|avariad|rasgad|trincad|violad|vazad"
NOT_RECEIVED = r"nao (recebi|chegou|foi entregue|entregaram|me entregaram|recebemos)|ainda nao|aguardando (o produto|a entrega|entrega|meu pedido|o pedido|chegar)|\bcade\b"
LATE = r"atras|demor|fora do prazo|passou do prazo|prazo (de entrega )?(ja )?(venceu|expirou|passou|esgotou)|ultrapass"
QUALITY = r"qualidade|defeito|nao funciona|parou de funcionar|estragou|quebrou|fragil|mal acabad"

DRIVERS = [
    "Cancelled / never shipped",
    "Wrong item / not as described",
    "Missing item",
    "Damaged",
    "Late delivery",
    "Says not received, but marked delivered",
    "Product quality",
    "Other",
    "No comment",
]


def norm(text) -> str:
    """lower case, accents removed: 'Não recebi' -> 'nao recebi'"""
    if not isinstance(text, str):
        return ""
    return unicodedata.normalize("NFKD", text.lower()).encode("ascii", "ignore").decode()


def classify(text, status: str, late: bool, delivered_before_review: bool) -> str:
    t = norm(text)
    if status in ("canceled", "unavailable"):
        return "Cancelled / never shipped"
    if re.search(WRONG, t):
        return "Wrong item / not as described"
    if re.search(MISSING, t):
        return "Missing item"
    if re.search(DAMAGED, t):
        return "Damaged"
    says_not_received = bool(re.search(NOT_RECEIVED, t))
    if late or status != "delivered" or re.search(LATE, t):
        return "Late delivery"
    if says_not_received:
        # on time, but the review says it never came
        return "Says not received, but marked delivered" if delivered_before_review else "Late delivery"
    if re.search(QUALITY, t):
        return "Product quality"
    return "Other" if t.strip() else "No comment"
