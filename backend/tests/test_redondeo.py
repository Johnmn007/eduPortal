from decimal import Decimal

import pytest

from app.crud import redondear


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        (Decimal("12.5"), 13),
        (Decimal("12.49"), 12),
        (Decimal("13.5"), 14),
        (Decimal("0"), 0),
    ],
)
def test_redondeo_tipo_javascript(valor, esperado):
    assert redondear(valor) == esperado
