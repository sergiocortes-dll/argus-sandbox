"""Divide una cuenta entre varias personas."""


def por_persona(total, propina, personas):
    """Devuelve lo que paga cada persona, con la propina (en %) incluida."""
    if personas < 1:
        raise ValueError("Debe haber al menos una persona")
    return round(total / personas * (1 + propina // 100), 2)
