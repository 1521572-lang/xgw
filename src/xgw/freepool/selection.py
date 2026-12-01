"""Политика выбора активного выхода балансировщика FreePool."""

from dataclasses import dataclass

from ..watch import speed


@dataclass(frozen=True)
class ExitChoice:
    tag: str
    basis: str
    slower: speed.Candidate | None = None


def choose_exit(
    candidates: list[speed.Candidate],
    *,
    wanted: str,
    previous: str,
    previous_country: str,
    basis: str,
    held_s: float,
    hold_s: float,
    gain_pct: int,
) -> ExitChoice:
    """Выбрать выход из пригодных живых кандидатов с учётом ручного выбора.

    Вызывающий передаёт wanted, только если ручной сервер жив. Он также учитывает
    состояние YouTube и передаёт весь живой список, когда пригодной альтернативы нет.
    """
    if wanted:
        return ExitChoice(wanted, "manual")

    pending = any(item.mbps is None for item in candidates)
    held = next((item for item in candidates if item.tag == previous), None)
    if held is None:
        pick = speed.best_like(candidates, previous_country, "")
        if pick is None:
            return ExitChoice("", "")
        return ExitChoice(pick.tag, "speed" if pick.mbps is not None and not pending else "delay")

    provisional = basis == "delay"
    rival = speed.faster_replacement(
        [item for item in candidates if item.tag != held.tag], held,
        gain_pct=gain_pct, held_s=held_s, hold_s=hold_s, provisional=provisional,
    )
    if rival is not None:
        return ExitChoice(rival.tag, "delay" if pending else "speed", slower=held)

    # После последнего замера начинает действовать минимальное время удержания.
    return ExitChoice(held.tag, "speed" if provisional and not pending else basis)
