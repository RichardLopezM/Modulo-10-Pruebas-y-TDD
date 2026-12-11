from unittest.mock import MagicMock, patch

import httpx
import pytest

from src.pricing import calcular_total_orden, obtener_descuento_cupon_remoto


@patch("src.pricing.obtener_descuento_cupon_remoto", return_value=0.25)
def test_calcular_total_con_cupon_remoto_mockeado(mock_servicio: MagicMock) -> None:
    # 10 * 100 = 1000 -> -10% volumen = 900 -> -25% cupón remoto = 675.0
    total = calcular_total_orden(
        cantidad=10,
        precio_unitario=100.0,
        cupon="VIP25",
        usar_servicio_remoto=True,
    )

    assert total == 675.0
    mock_servicio.assert_called_once_with("VIP25")


@patch("src.pricing.httpx.get")
def test_obtener_descuento_remoto_parsea_respuesta_http(mock_get: MagicMock) -> None:
    respuesta_falsa = MagicMock()
    respuesta_falsa.json.return_value = {"activo": True, "descuento": 0.20}
    mock_get.return_value = respuesta_falsa

    descuento = obtener_descuento_cupon_remoto("VERANO20")

    assert descuento == 0.20
    mock_get.assert_called_once_with(
        "https://api.cupones.interno/v1/validar/VERANO20",
        timeout=3.0,
    )
    respuesta_falsa.raise_for_status.assert_called_once()


@patch("src.pricing.httpx.get")
def test_obtener_descuento_remoto_cupon_inactivo_lanza_error(
    mock_get: MagicMock,
) -> None:
    respuesta_falsa = MagicMock()
    respuesta_falsa.json.return_value = {"activo": False, "descuento": 0.0}
    mock_get.return_value = respuesta_falsa

    with pytest.raises(ValueError, match="Cupón inactivo"):
        obtener_descuento_cupon_remoto("EXPIRADO")


@patch("src.pricing.httpx.get", side_effect=httpx.ConnectError("Sin conexión"))
def test_obtener_descuento_remoto_fallo_de_red(mock_get: MagicMock) -> None:
    with pytest.raises(httpx.ConnectError):
        obtener_descuento_cupon_remoto("VIP25")

    mock_get.assert_called_once()
