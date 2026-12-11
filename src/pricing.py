import httpx

CUPONES_VALIDOS: dict[str, float] = {
    "PROMO15": 0.15,
}


def _obtener_descuento_volumen(cantidad: int) -> float:
    if cantidad >= 10:
        return 0.10
    if cantidad >= 5:
        return 0.05
    return 0.0


def obtener_descuento_cupon_remoto(cupon: str) -> float:
    """Consulta un microservicio externo para validar cupones dinámicos."""
    respuesta = httpx.get(
        f"https://api.cupones.interno/v1/validar/{cupon}",
        timeout=3.0,
    )
    respuesta.raise_for_status()
    datos = respuesta.json()
    if not datos.get("activo", False):
        raise ValueError(f"Cupón inactivo o no válido: {cupon}")
    return float(datos["descuento"])


def calcular_total_orden(
    cantidad: int,
    precio_unitario: float,
    cupon: str | None = None,
    usar_servicio_remoto: bool = False,
) -> float:
    if cantidad <= 0:
        raise ValueError("La cantidad debe ser mayor a cero")
    if precio_unitario <= 0:
        raise ValueError("El precio unitario debe ser mayor a cero")

    subtotal = cantidad * precio_unitario
    total = subtotal * (1.0 - _obtener_descuento_volumen(cantidad))

    if cupon is not None:
        if usar_servicio_remoto:
            descuento_cupon = obtener_descuento_cupon_remoto(cupon)
        elif cupon in CUPONES_VALIDOS:
            descuento_cupon = CUPONES_VALIDOS[cupon]
        else:
            raise ValueError(f"Cupón no válido: {cupon}")
        total *= 1.0 - descuento_cupon

    return round(total, 2)
