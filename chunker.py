def dividir_en_fragmentos(texto: str, tamano_max: int = 1000, solapamiento: int = 1) -> list[str]:
    """
    Divide un texto en fragmentos de hasta 'tamano_max' caracteres,
    sin cortar líneas por la mitad. Las últimas 'solapamiento' líneas
    de cada fragmento se repiten al inicio del siguiente, para no
    perder contexto en los cortes.
    """
    lineas = [linea.strip() for linea in texto.splitlines() if linea.strip()]

    fragmentos = []
    actual = []   # líneas del fragmento que se está armando
    largo = 0     # cantidad de caracteres acumulados

    for linea in lineas:
        # Si agregar esta línea supera el máximo, cerramos el fragmento actual
        if actual and largo + len(linea) > tamano_max:
            fragmentos.append("\n".join(actual))
            # El nuevo fragmento arranca con las últimas líneas del anterior
            actual = actual[-solapamiento:] if solapamiento > 0 else []
            largo = sum(len(l) for l in actual)

        actual.append(linea)
        largo += len(linea)

    # Guardamos lo que quedó del último fragmento
    if actual:
        fragmentos.append("\n".join(actual))

    return fragmentos