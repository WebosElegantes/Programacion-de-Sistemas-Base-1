from dataclasses import dataclass
from typing import Any
from TokenTypes import TokenType


@dataclass
class Token:
    type: TokenType
    value: Any
    linea: int
    columna: int = 1
    posicion: int = 0

    def __str__(self) -> str:
        return f"Token({self.type}, {repr(self.value)}, linea={self.linea}, col={self.columna})"

    def __repr__(self) -> str:
        return (f"Token(type={self.type}, value={self.value!r}, "
                f"linea={self.linea}, columna={self.columna}, posicion={self.posicion})")

    def __eq__(self, other) -> bool:
        if not isinstance(other, Token):
            return False
        return self.type == other.type and self.value == other.value

    # token.is_type(TokenType.NUMERO)
    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type

    # token.has_value("avanzar")
    def has_value(self, expected_value: Any) -> bool:
        return self.value == expected_value

    # token.matches(TokenType.NUMERO, 100)
    def matches(self, token_type: TokenType, value: Any = None) -> bool:
        if value is None:
            return self.is_type(token_type)
        return self.is_type(token_type) and self.has_value(value)

    # Métodos específicos para tipos comunes
    def is_sentence(self) -> bool:
        return self.is_type(TokenType.SENTENCIA)

    def is_numeric(self) -> bool:
        return self.is_type(TokenType.NUMERO)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)

    def is_boolean(self) -> bool:
        return self.is_type(TokenType.BOOLEANO)

    def is_keyword(self) -> bool:
        return self.type in [
            TokenType.SI,
            TokenType.ENTONCES,
            TokenType.SINO,
            TokenType.FIN_SI,
            TokenType.MIENTRAS,
            TokenType.FIN_MIENTRAS,
            TokenType.PARA,
            TokenType.FIN_PARA,
            TokenType.REPETIR,
            TokenType.FIN_REPETIR,
            TokenType.FUNCION,
        ]

    # ------------------------------------------------------------------
    # Operadores
    # ------------------------------------------------------------------
    def is_arithmetic_operator(self) -> bool:
        """+  -  *  /  %"""
        return self.type in [
            TokenType.SUMA,
            TokenType.RESTA,
            TokenType.MULTIPLICACION,
            TokenType.DIVISION,
            TokenType.MODULO,
        ]

    def is_assignment_operator(self) -> bool:
        """="""
        return self.is_type(TokenType.ASIGNACION)

    def is_comparison_operator(self) -> bool:
        """==  !=  <  >  <=  >="""
        return self.type in [
            TokenType.IGUAL,
            TokenType.DIFERENTE,
            TokenType.MENOR,
            TokenType.MAYOR,
            TokenType.MENOR_IGUAL,
            TokenType.MAYOR_IGUAL,
        ]

    def is_logical_operator(self) -> bool:
        """y  o  !"""
        return self.type in [
            TokenType.AND,
            TokenType.OR,
            TokenType.NOT,
        ]

    def is_operator(self) -> bool:
        """Cualquier operador: asignación, aritmético, comparación o lógico"""
        return (self.is_assignment_operator()
                or self.is_arithmetic_operator()
                or self.is_comparison_operator()
                or self.is_logical_operator())

    # ------------------------------------------------------------------
    # Delimitadores
    # ------------------------------------------------------------------
    def is_comma(self) -> bool:
        return self.is_type(TokenType.COMA)

    def is_dot(self) -> bool:
        return self.is_type(TokenType.PUNTO)

    def is_semicolon(self) -> bool:
        return self.is_type(TokenType.PUNTO_COMA)

    def is_colon(self) -> bool:
        return self.is_type(TokenType.DOS_PUNTOS)

    def is_delimiter(self) -> bool:
        """,  .  ;  :"""
        return self.is_comma() or self.is_dot() or self.is_semicolon() or self.is_colon()

    # ------------------------------------------------------------------
    # Símbolos de agrupación
    # ------------------------------------------------------------------
    def is_paren(self) -> bool:
        """( o )"""
        return self.type in [TokenType.PAREN_IZQ, TokenType.PAREN_DER]

    def is_brace(self) -> bool:
        """{ o }"""
        return self.type in [TokenType.LLAVE_IZQ, TokenType.LLAVE_DER]

    def is_bracket(self) -> bool:
        """[ o ]"""
        return self.type in [TokenType.CORCHETE_IZQ, TokenType.CORCHETE_DER]

    def is_opening_symbol(self) -> bool:
        return self.type in [
            TokenType.PAREN_IZQ,
            TokenType.LLAVE_IZQ,
            TokenType.CORCHETE_IZQ,
        ]

    def is_closing_symbol(self) -> bool:
        return self.type in [
            TokenType.PAREN_DER,
            TokenType.LLAVE_DER,
            TokenType.CORCHETE_DER,
        ]

    def is_grouping(self) -> bool:
        """( )  { }  [ ]"""
        return self.is_paren() or self.is_brace() or self.is_bracket()

    # ------------------------------------------------------------------
    # Palabras clave de cierre
    # ------------------------------------------------------------------
    def is_fin_si(self) -> bool:
        return self.matches(TokenType.FIN_SI, "fin_si")

    def is_fin_mientras(self) -> bool:
        return self.matches(TokenType.FIN_MIENTRAS, "fin_mientras")

    def is_fin_para(self) -> bool:
        return self.matches(TokenType.FIN_PARA, "fin_para")

    def is_fin_repetir(self) -> bool:
        return self.matches(TokenType.FIN_REPETIR, "fin_repetir")

    def is_closing_keyword(self) -> bool:
        """fin_si, fin_mientras, fin_para o fin_repetir"""
        return (self.is_fin_si() or self.is_fin_mientras()
                or self.is_fin_para() or self.is_fin_repetir())

    # ------------------------------------------------------------------
    # Clasificación general
    # ------------------------------------------------------------------
    def clasificar(self) -> list:
        """Devuelve los nombres de las categorías léxicas a las que pertenece el token"""
        categorias = {
            "operador_aritmetico": self.is_arithmetic_operator,
            "operador_asignacion": self.is_assignment_operator,
            "operador_comparacion": self.is_comparison_operator,
            "operador_logico": self.is_logical_operator,
            "delimitador": self.is_delimiter,
            "agrupacion": self.is_grouping,
            "palabra_cierre": self.is_closing_keyword,
        }
        return [nombre for nombre, validar in categorias.items() if validar()]

    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    # Métodos adicionales para estructuras de control específicas
    def is_if(self) -> bool:
        return self.matches(TokenType.SI, "si")

    def is_else(self) -> bool:
        return self.matches(TokenType.SINO, "sino")

    def is_while(self) -> bool:
        return self.matches(TokenType.MIENTRAS, "mientras")

    def is_for(self) -> bool:
        return self.matches(TokenType.PARA, "para")

    def is_repeat(self) -> bool:
        return self.matches(TokenType.REPETIR, "repetir")
