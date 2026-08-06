"""CLI del agente cultural (Workout 3).

Uso:
  python main.py
  python main.py --max-turns 4
  python main.py --interactivo --max-turns 6
"""

from __future__ import annotations

import argparse
import json

import config
from agent import procesar_turno, run_demo
from state import crear_estado

# Función para ejecutar el modo chat por terminal con los 4 mensajes
def _interactivo(max_turns: int) -> dict:
    estado = crear_estado("")
    print("Modo interactivo. Escribe mensajes (vacío o 'salir' para terminar).\n")
    for _ in range(max_turns):
        mensaje = input("Tú: ").strip()
        if not mensaje or mensaje.lower() in {"salir", "exit", "quit"}:
            break
        estado = procesar_turno(estado, mensaje)
        print("Agente:", estado.get("respuesta") or "(sin respuesta)")
        if estado.get("plan"):
            print("Plan:", estado["plan"])
        print("done:", estado.get("done"), "| error:", estado.get("error"))
        print()
        if estado.get("done") or estado.get("error"):
            break
    else:
        if not estado.get("done") and not estado.get("error"):
            estado["respuesta"] = (
                estado.get("respuesta")
                or "He parado por max_turns; esto es lo que llevo del plan."
            )
    return estado


def main() -> None:
    parser = argparse.ArgumentParser(description="Agente tarde cultural")
    parser.add_argument(
        "--interactivo",
        action="store_true",
        help="Chat por terminal turno a turno (puedes también ejecutar por terminal el guion demo de 4 turnos)",
    )
    parser.add_argument("--max-turns", type=int, default=config.MAX_TURNS_DEFAULT)
    args = parser.parse_args()

    if args.interactivo:
        resultado = _interactivo(args.max_turns)
    else:
        resultado = run_demo(max_turns=args.max_turns)

    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
