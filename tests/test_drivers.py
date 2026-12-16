import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from drivers import classify, norm  # noqa: E402


def c(text, status="delivered", late=False, after=True):
    return classify(text, status, late, after)


def test_accents_removed():
    assert norm("Não recebi o PRODUTO") == "nao recebi o produto"


def test_keyword_traps_fixed():
    assert c("chegou antes do prazo, mas nao gostei") == "Other"        # 'prazo' is not a late complaint
    assert c("a cadeira quebrou") == "Product quality"                  # 'cadeira' does not mean 'cade'
    assert c("isso e uma falta de respeito") == "Other"                 # 'falta de respeito' is not a missing item


def test_main_drivers():
    assert c("comprei 2 e so recebi um") == "Missing item"
    assert c("recebi o produto errado") == "Wrong item / not as described"
    assert c("veio quebrado") == "Damaged"
    assert c("ainda nao recebi", late=True) == "Late delivery"
    assert c("nao recebi o produto") == "Says not received, but marked delivered"
    assert c("nao recebi o produto", after=False) == "Late delivery"
    assert c(None, status="canceled") == "Cancelled / never shipped"
    assert c(None) == "No comment"
