"""Plan 003, Fase 2 (T-003-05): tipos públicos de M09 `egm.conclusiones` (P-003-04).

P-003-04 (NFR-000-02, FR-003-04): `CifrasClave`, `Conclusion` e `ItemConclusion` son inmutables;
todo número que exponen es un `Conteo` (o la longitud de una tupla de cruces, NC-P003-2); `caso`
solo admite los cuatro valores de la arquitectura §6.1, M09. Los esperados salen de la
arquitectura y del plan, no del código.
"""

import dataclasses
import typing

import pytest

from egm.conclusiones import (
    CASOS,
    Cifra,
    CifraCeldas,
    CifrasClave,
    Conclusion,
    Cruce,
    ItemConclusion,
)
from egm.modelo import Conteo, Enfoque, RefFila

TIPOS = (Cifra, Cruce, CifraCeldas, CifrasClave, ItemConclusion, Conclusion)


def _conteo(*filas: int) -> Conteo:
    return Conteo(tuple(RefFila(str(f), f) for f in filas))


def _cifra(n: int = 1, total: int = 2) -> Cifra:
    return Cifra(n=_conteo(*range(2, 2 + n)), total=_conteo(*range(2, 2 + total)))


def _celdas() -> CifraCeldas:
    return CifraCeldas(cruces=(Cruce("A", "x", _conteo(2)),), estudios=_conteo(2))


def _cifras() -> CifrasClave:
    return CifrasClave(
        documentos=_cifra(),
        empiricos=_cifra(),
        mapa=_cifra(),
        pendientes=_cifra(),
        celdas_con_estudios=_celdas(),
        celdas_sin_estudios=CifraCeldas(cruces=(Cruce("A", "y", _conteo()),), estudios=_conteo(2)),
    )


def _item() -> ItemConclusion:
    return ItemConclusion(rotulo="A", conteo=_conteo(2))


def _conclusion(caso: str = "con_casos", numero: int = 1) -> Conclusion:
    return Conclusion(
        numero=numero,
        caso=caso,  # type: ignore[arg-type]
        sosten=_conteo(2),
        revisados=_conteo(2),
        detalle=(_item(),),
    )


def test_p_003_04_son_inmutables() -> None:
    """P-003-04 · NFR-000-02, FR-003-04: ningún tipo público deja cambiar un campo."""
    instancias: tuple[typing.Any, ...] = (
        _cifra(),
        Cruce("A", "x", _conteo(2)),
        _celdas(),
        _cifras(),
        _item(),
        _conclusion(),
    )
    for instancia in instancias:
        campo = dataclasses.fields(instancia)[0].name
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(instancia, campo, None)
    assert {type(i) for i in instancias} == set(TIPOS)


def test_p_003_04_todo_numero_es_un_conteo() -> None:
    """P-003-04 · NFR-000-02: ningún campo es un `int` o `float` suelto; los números son `Conteo`.

    La única excepción es `Conclusion.numero`, que identifica la conclusión (1 a 6) y no es una
    cifra. El total de celdas y el número de cruces son la longitud de una tupla (NC-P003-2).
    """
    for tipo in TIPOS:
        pistas = typing.get_type_hints(tipo)
        for campo in dataclasses.fields(tipo):
            if (tipo, campo.name) == (Conclusion, "numero"):
                continue
            assert pistas[campo.name] not in (int, float, bool), f"{tipo.__name__}.{campo.name}"
    cifras = _cifras()
    assert len(cifras.celdas_con_estudios.cruces) == 1
    assert cifras.celdas_con_estudios.n == 1
    assert cifras.celdas_sin_estudios.n == 1
    assert cifras.total_celdas == 2


def test_p_003_04_cada_cifra_lleva_n_y_total() -> None:
    """P-003-04 · FR-003-04: cada cifra de `CifrasClave` trae su $n$ y su $N$ como `Conteo`."""
    cifras = _cifras()
    for cifra in (cifras.documentos, cifras.empiricos, cifras.mapa, cifras.pendientes):
        assert isinstance(cifra.n, Conteo)
        assert isinstance(cifra.total, Conteo)


def test_p_003_04_caso_solo_admite_los_cuatro_valores() -> None:
    """P-003-04 · FR-003-04, arquitectura §6.1 M09: cuatro casos y ningún otro."""
    esperados = ("con_casos", "sin_casos", "sin_estudios_filtro", "no_disponible")
    assert set(CASOS) == set(esperados)
    assert set(typing.get_args(typing.get_type_hints(Conclusion)["caso"])) == set(esperados)
    for caso in esperados:
        assert _conclusion(caso).caso == caso
    for invalido in ("con casos", "", "brecha", "sin_estudios"):
        with pytest.raises(ValueError, match="caso"):
            _conclusion(invalido)


@pytest.mark.parametrize("numero", [0, 7, -1])
def test_p_003_04_numero_de_conclusion_de_uno_a_seis(numero: int) -> None:
    """P-003-04 · FR-003-04: una conclusión es la 1, 2, 3, 4, 5 o 6."""
    with pytest.raises(ValueError, match="número"):
        _conclusion(numero=numero)
    assert [_conclusion(numero=n).numero for n in range(1, 7)] == [1, 2, 3, 4, 5, 6]


def test_p_003_04_detalle_admite_las_partes_del_plan() -> None:
    """P-003-04 · FR-003-04: el item guarda cruces, niveles, enfoque, pares, composición, textos."""
    item = ItemConclusion(
        rotulo="A",
        conteo=_conteo(2, 3),
        cruce=("A", "x"),
        por_nivel=(("Estudio de caso", _conteo(2)),),
        por_enfoque=((Enfoque.SIN_CLASIFICAR, _conteo(3)),),
        par=("x", "y"),
        composicion=(("sin diligenciar", _conteo(3)),),
        textos=((RefFila("2", 2), (("indicadores", "texto tal cual"), ("vacio", None))),),
    )
    assert item.conteo.valor == 2
    assert item.por_nivel[0][1].valor == 1
    assert item.textos[0][1][1][1] is None
    vacio = _item()
    assert vacio.cruce is None
    assert vacio.por_nivel == vacio.por_enfoque == vacio.composicion == vacio.textos == ()
