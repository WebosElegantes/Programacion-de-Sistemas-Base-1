# main.py - U2 A2: Práctica Extensión de Validadores Léxicos en Token (Sesión del 10 de septiembre)
from Scanner import Scanner
from TokenTypes import TokenType, PALABRAS_CIERRE
from error_handler import ErrorHandler
from error_reporter import ErrorReporter


# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
def escanear(codigo: str, error_handler: ErrorHandler = None):
    """Crea un Scanner, escanea el código y devuelve (scanner, tokens)."""
    scanner = Scanner(codigo, error_handler)
    return scanner, scanner.scan_tokens()


# ----------------------------------------------------------------------
# Prueba 1: programa completo -> tabla de tokens y sus categorías
# ----------------------------------------------------------------------
PROGRAMA = '''// Programa de prueba
x = 10 + 5 - 3 * 2 / 4 % 3
si x == 1 y x != 2 o !verdadero entonces
    avanzar (x)
fin_si
mientras x < 5 y x > 0 o x <= 9 y x >= 1
    girar 90
fin_mientras
para i = 1 : 10
    coords = [1, 2]; punto.x
fin_para
repetir 4 {
    avanzar 50
}
fin_repetir
'''


def prueba_programa():
    print("=" * 60)
    print("PRUEBA 1: Escaneo de un programa completo")
    print("=" * 60)

    error_handler = ErrorHandler()
    _, tokens = escanear(PROGRAMA, error_handler)

    print(f"{'LÍN':<4} {'COL':<4} {'LEXEMA':<14} {'TIPO':<16} CATEGORÍAS")
    for t in tokens:
        if t.type in (TokenType.NUEVA_LINEA, TokenType.EOF):
            continue
        lexema = repr(t.value) if not isinstance(t.value, str) else t.value
        print(f"{t.linea:<4} {t.columna:<4} {lexema:<14} {t.type.name:<16} {', '.join(t.clasificar())}")

    ErrorReporter.print_errors(error_handler.errores, error_handler.warnings, source_code=PROGRAMA)
    return not error_handler.has_errores


# ----------------------------------------------------------------------
# Prueba 2: cada lexema se escanea por separado y debe cumplir
#           exactamente el validador esperado
# ----------------------------------------------------------------------
# lexema -> (validador que debe dar True, categoría general)
CASOS = [
    # Operadores aritméticos
    ("+", "is_arithmetic_operator"), ("-", "is_arithmetic_operator"),
    ("*", "is_arithmetic_operator"), ("/", "is_arithmetic_operator"),
    ("%", "is_arithmetic_operator"),
    # Operadores de comparación
    ("==", "is_comparison_operator"), ("!=", "is_comparison_operator"),
    ("<", "is_comparison_operator"), (">", "is_comparison_operator"),
    ("<=", "is_comparison_operator"), (">=", "is_comparison_operator"),
    # Operadores lógicos
    ("y", "is_logical_operator"), ("o", "is_logical_operator"),
    ("!", "is_logical_operator"),
    # Delimitadores
    (",", "is_comma"), (".", "is_dot"), (";", "is_semicolon"), (":", "is_colon"),
    # Agrupación
    ("(", "is_paren"), (")", "is_paren"),
    ("{", "is_brace"), ("}", "is_brace"),
    ("[", "is_bracket"), ("]", "is_bracket"),
    # Palabras clave de cierre
    ("fin_si", "is_fin_si"), ("fin_mientras", "is_fin_mientras"),
    ("fin_para", "is_fin_para"), ("fin_repetir", "is_fin_repetir"),
]

# Validadores de grupo que se consultan para comprobar que no hay solapamientos
GRUPOS = [
    "is_arithmetic_operator", "is_comparison_operator", "is_logical_operator",
    "is_delimiter", "is_grouping", "is_closing_keyword",
]

# Qué validadores de grupo deben ser True para cada validador específico
GRUPO_DE = {
    "is_arithmetic_operator": "is_arithmetic_operator",
    "is_comparison_operator": "is_comparison_operator",
    "is_logical_operator": "is_logical_operator",
    "is_comma": "is_delimiter", "is_dot": "is_delimiter",
    "is_semicolon": "is_delimiter", "is_colon": "is_delimiter",
    "is_paren": "is_grouping", "is_brace": "is_grouping", "is_bracket": "is_grouping",
    "is_fin_si": "is_closing_keyword", "is_fin_mientras": "is_closing_keyword",
    "is_fin_para": "is_closing_keyword", "is_fin_repetir": "is_closing_keyword",
}


def prueba_lexemas():
    print("\n" + "=" * 60)
    print("PRUEBA 2: Validadores por lexema")
    print("=" * 60)

    fallos = 0
    for lexema, validador in CASOS:
        _, tokens = escanear(lexema)
        token = tokens[0]

        ok_especifico = getattr(token, validador)()
        grupo_esperado = GRUPO_DE[validador]
        # El token debe pertenecer a su grupo y a ningún otro
        ok_grupos = all(getattr(token, g)() == (g == grupo_esperado) for g in GRUPOS)

        ok = ok_especifico and ok_grupos
        fallos += 0 if ok else 1
        print(f"  [{'OK' if ok else 'FALLA'}] {lexema!r:<16} {token.type.name:<16} -> {validador}")

    print(f"\n  Resultado: {len(CASOS) - fallos}/{len(CASOS)} casos correctos.")
    return fallos == 0


# ----------------------------------------------------------------------
# Prueba 3: palabras clave de cierre registradas en el Scanner
# ----------------------------------------------------------------------
def prueba_palabras_cierre():
    print("\n" + "=" * 60)
    print("PRUEBA 3: Palabras clave de cierre registradas en Scanner")
    print("=" * 60)

    scanner = Scanner("")
    resultado = scanner.verify_closing_keywords()
    for lexema, ok in resultado.items():
        tipo = PALABRAS_CIERRE[lexema].name
        print(f"  [{'OK' if ok else 'FALLA'}] {lexema:<14} -> TokenType.{tipo}")
    return all(resultado.values())


# ----------------------------------------------------------------------
# Prueba 4: los errores léxicos siguen reportándose
# ----------------------------------------------------------------------
def prueba_errores():
    print("\n" + "=" * 60)
    print("PRUEBA 4: Errores léxicos (carácter desconocido)")
    print("=" * 60)

    codigo = "avanzar 50 @\nfin_si\n"
    error_handler = ErrorHandler()
    _, tokens = escanear(codigo, error_handler)

    ErrorReporter.print_errors(error_handler.errores, error_handler.warnings, source_code=codigo)
    # Debe haber exactamente 1 error y el fin_si debe reconocerse igual
    return (error_handler.get_error_count() == 1
            and any(t.is_fin_si() for t in tokens))


def main():
    resultados = {
        "Programa completo sin errores": prueba_programa(),
        "Validadores por lexema": prueba_lexemas(),
        "Palabras clave de cierre": prueba_palabras_cierre(),
        "Reporte de errores léxicos": prueba_errores(),
    }

    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)
    for nombre, ok in resultados.items():
        print(f"  {'✅' if ok else '❌'} {nombre}")

    if all(resultados.values()):
        print("\n✅ Todas las pruebas pasaron.")
    else:
        print("\n⚠️ Alguna prueba falló.")


if __name__ == "__main__":
    main()
