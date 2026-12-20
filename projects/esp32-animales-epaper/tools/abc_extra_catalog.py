#!/usr/bin/env python3
"""
Catalogo canonico de las 54 palabras extra (Slots 1 y 2) para las 27 letras
del Modo 2: Abecedario (3 dibujos por cada letra = 81 ejemplos totales).

12 palabras reutilizan sprites+nombres+sonidos de ANIMALS[24] (sin costo extra de
sprites) y 42 son sprites vectoriales nuevos 512x512 -> 128x128 1-bit.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

# Cada entrada por letra: (slot1_dict, slot2_dict) con claves:
#   id, word_upper, tts_phrase, reused_animal_id (str|None)
ABC_EXTRA_BY_LETTER: List[Tuple[str, Dict[str, Optional[str]], Dict[str, Optional[str]]]] = [
    ("A", {"id": "arbol", "word": "ÁRBOL", "phrase": "A de árbol.", "reused": None},
          {"id": "arana", "word": "ARAÑA", "phrase": "A de araña.", "reused": None}),
    ("B", {"id": "benteveo", "word": "BENTEVEO", "phrase": "Ve larga de benteveo.", "reused": "benteveo"},
          {"id": "banana", "word": "BANANA", "phrase": "Ve larga de banana.", "reused": None}),
    ("C", {"id": "caracol", "word": "CARACOL", "phrase": "Ce de caracol.", "reused": None},
          {"id": "caballo", "word": "CABALLO", "phrase": "Ce de caballo.", "reused": "caballo"}),
    ("D", {"id": "dinosaurio", "word": "DINOSAURIO", "phrase": "De de dinosaurio.", "reused": None},
          {"id": "delfin", "word": "DELFÍN", "phrase": "De de delfín.", "reused": None}),
    ("E", {"id": "estrella", "word": "ESTRELLA", "phrase": "E de estrella.", "reused": None},
          {"id": "esqueleto", "word": "ESQUELETO", "phrase": "E de esqueleto.", "reused": "esqueleto"}),
    ("F", {"id": "flor", "word": "FLOR", "phrase": "Efe de flor.", "reused": None},
          {"id": "frutilla", "word": "FRUTILLA", "phrase": "Efe de frutilla.", "reused": None}),
    ("G", {"id": "gorrion", "word": "GORRIÓN", "phrase": "Ge de gorrión.", "reused": "gorrion"},
          {"id": "grillo", "word": "GRILLO", "phrase": "Ge de grillo.", "reused": "grillo"}),
    ("H", {"id": "hornero", "word": "HORNERO", "phrase": "Hache de hornero.", "reused": "hornero"},
          {"id": "hongo", "word": "HONGO", "phrase": "Hache de hongo.", "reused": None}),
    ("I", {"id": "iman", "word": "IMÁN", "phrase": "I de imán.", "reused": None},
          {"id": "iglu", "word": "IGLÚ", "phrase": "I de iglú.", "reused": None}),
    ("J", {"id": "jugo", "word": "JUGO", "phrase": "Jota de jugo.", "reused": None},
          {"id": "jabon", "word": "JABÓN", "phrase": "Jota de jabón.", "reused": None}),
    ("K", {"id": "kiwi", "word": "KIWI", "phrase": "Ka de kiwi.", "reused": None},
          {"id": "kayak", "word": "KAYAK", "phrase": "Ka de kayak.", "reused": None}),
    ("L", {"id": "luna", "word": "LUNA", "phrase": "Ele de luna.", "reused": None},
          {"id": "lechuza", "word": "LECHUZA", "phrase": "Ele de lechuza.", "reused": "lechuza"}),
    ("M", {"id": "manzana", "word": "MANZANA", "phrase": "Eme de manzana.", "reused": None},
          {"id": "monstruo", "word": "MONSTRUO", "phrase": "Eme de monstruo.", "reused": "monstruo"}),
    ("N", {"id": "naranja", "word": "NARANJA", "phrase": "Ene de naranja.", "reused": None},
          {"id": "nido", "word": "NIDO", "phrase": "Ene de nido.", "reused": None}),
    ("~", {"id": "noquis", "word": "ÑOQUIS", "phrase": "Eñe de ñoquis.", "reused": None},
          {"id": "nu", "word": "ÑU", "phrase": "Eñe de ñu.", "reused": None}),
    ("O", {"id": "oso", "word": "OSO", "phrase": "O de oso.", "reused": None},
          {"id": "ojo", "word": "OJO", "phrase": "O de ojo.", "reused": None}),
    ("P", {"id": "perro", "word": "PERRO", "phrase": "Pe de perro.", "reused": "perro"},
          {"id": "pelota", "word": "PELOTA", "phrase": "Pe de pelota.", "reused": None}),
    ("Q", {"id": "quirquincho", "word": "QUIRQUINCHO", "phrase": "Cu de quirquincho.", "reused": None},
          {"id": "quitasol", "word": "QUITASOL", "phrase": "Cu de quitasol.", "reused": None}),
    ("R", {"id": "raton", "word": "RATÓN", "phrase": "Erre de ratón.", "reused": None},
          {"id": "regalo", "word": "REGALO", "phrase": "Erre de regalo.", "reused": None}),
    ("S", {"id": "sapo", "word": "SAPO", "phrase": "Ese de sapo.", "reused": "sapo"},
          {"id": "sandia", "word": "SANDÍA", "phrase": "Ese de sandía.", "reused": None}),
    ("T", {"id": "tortuga", "word": "TORTUGA", "phrase": "Te de tortuga.", "reused": "tortuga"},
          {"id": "tigre", "word": "TIGRE", "phrase": "Te de tigre.", "reused": "tigre"}),
    ("U", {"id": "unicornio", "word": "UNICORNIO", "phrase": "U de unicornio.", "reused": None},
          {"id": "urraca", "word": "URRACA", "phrase": "U de urraca.", "reused": None}),
    ("V", {"id": "velero", "word": "VELERO", "phrase": "Ve corta de velero.", "reused": None},
          {"id": "violin", "word": "VIOLÍN", "phrase": "Ve corta de violín.", "reused": None}),
    ("W", {"id": "wombat", "word": "WOMBAT", "phrase": "Doble ve de uombat.", "reused": None},
          {"id": "wok", "word": "WOK", "phrase": "Doble ve de uoc.", "reused": None}),
    ("X", {"id": "xilofonista", "word": "XILOFONISTA", "phrase": "Equis de xilofonista.", "reused": None},
          {"id": "xolo", "word": "XOLO", "phrase": "Equis de solo.", "reused": None}),
    ("Y", {"id": "yate", "word": "YATE", "phrase": "I griega de yate.", "reused": None},
          {"id": "yacare", "word": "YACARÉ", "phrase": "I griega de yacaré.", "reused": None}),
    ("Z", {"id": "zapato", "word": "ZAPATO", "phrase": "Zeta de zapato.", "reused": None},
          {"id": "zanahoria", "word": "ZANAHORIA", "phrase": "Zeta de zanahoria.", "reused": None}),
]


def new_sprite_ids() -> List[str]:
    out: List[str] = []
    for _, s1, s2 in ABC_EXTRA_BY_LETTER:
        for entry in (s1, s2):
            if entry["reused"] is None:
                out.append(str(entry["id"]))
    return out
