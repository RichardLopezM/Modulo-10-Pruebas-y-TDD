from hypothesis import given
from hypothesis import strategies as st

from src.pricing import calcular_total_orden


@given(
    cantidad=st.integers(min_value=1, max_value=10_000),
    precio=st.floats(
        min_value=0.01, max_value=100_000.0, allow_nan=False, allow_infinity=False
    ),
    cupon=st.sampled_from([None, "PROMO15"]),
)
def test_propiedad_total_acotado_entre_cero_y_subtotal(
    cantidad: int, precio: float, cupon: str | None
) -> None:
    """Invariante: el total nunca es negativo ni excede el subtotal redondeado."""
    total = calcular_total_orden(cantidad=cantidad, precio_unitario=precio, cupon=cupon)
    subtotal_max = round(cantidad * precio, 2)

    assert 0.0 <= total <= subtotal_max


@given(
    cantidad=st.integers(min_value=1, max_value=5_000),
    precio=st.floats(
        min_value=1.0, max_value=50_000.0, allow_nan=False, allow_infinity=False
    ),
)
def test_propiedad_cupon_siempre_reduce_o_iguala_el_precio(
    cantidad: int, precio: float
) -> None:
    """Invariante: aplicar PROMO15 nunca produce un total mayor que sin cupón."""
    sin_cupon = calcular_total_orden(
        cantidad=cantidad, precio_unitario=precio, cupon=None
    )
    con_cupon = calcular_total_orden(
        cantidad=cantidad, precio_unitario=precio, cupon="PROMO15"
    )

    assert con_cupon <= sin_cupon


@given(
    cantidad_menor=st.integers(min_value=1, max_value=499),
    incremento=st.integers(min_value=1, max_value=500),
    precio=st.floats(
        min_value=10.0, max_value=1_000.0, allow_nan=False, allow_infinity=False
    ),
)
def test_propiedad_monotonicidad_por_cantidad(
    cantidad_menor: int, incremento: int, precio: float
) -> None:
    """Invariante: comprar más unidades al mismo precio nunca cuesta menos en total."""
    cantidad_mayor = cantidad_menor + incremento
    total_menor = calcular_total_orden(cantidad=cantidad_menor, precio_unitario=precio)
    total_mayor = calcular_total_orden(cantidad=cantidad_mayor, precio_unitario=precio)

    assert total_mayor >= total_menor
