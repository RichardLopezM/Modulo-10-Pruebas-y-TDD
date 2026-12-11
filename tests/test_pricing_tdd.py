import pytest

from src.pricing import calcular_total_orden


def test_orden_sin_descuento_ni_cupon() -> None:
    total = calcular_total_orden(cantidad=2, precio_unitario=100.0)
    assert total == 200.0


def test_descuento_volumen_5_por_ciento() -> None:
    # 5 artículos * 100 = 500 -> menos 5% = 475.0
    total = calcular_total_orden(cantidad=5, precio_unitario=100.0)
    assert total == 475.0


def test_descuento_volumen_10_por_ciento() -> None:
    # 10 artículos * 50 = 500 -> menos 10% = 450.0
    total = calcular_total_orden(cantidad=10, precio_unitario=50.0)
    assert total == 450.0


def test_descuento_volumen_mas_cupon_promo15() -> None:
    # 10 * 100 = 1000 -> -10% volumen = 900 -> -15% cupón = 765.0
    total = calcular_total_orden(cantidad=10, precio_unitario=100.0, cupon="PROMO15")
    assert total == 765.0


@pytest.mark.parametrize(
    ("cantidad", "precio", "cupon"),
    [
        (0, 100.0, None),
        (-3, 50.0, None),
        (2, 0.0, None),
        (2, -10.0, None),
        (2, 100.0, "INVALIDO"),
    ],
)
def test_entradas_invalidas_lanzan_value_error(
    cantidad: int, precio: float, cupon: str | None
) -> None:
    with pytest.raises(ValueError):
        calcular_total_orden(cantidad=cantidad, precio_unitario=precio, cupon=cupon)
