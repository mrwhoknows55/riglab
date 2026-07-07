"""Validates LLM part picks against physical/electrical constraints and
auto-swaps failures for the cheapest compatible catalog alternative. Checks
run in this order: CPU/motherboard socket, RAM type, PSU wattage headroom,
GPU/case clearance — each operating on picks already fixed by earlier
checks. No re-prompting the LLM."""

from __future__ import annotations

from dataclasses import dataclass

from app.services.catalog import Catalog, Part

PSU_HEADROOM = 1.2


@dataclass
class Swap:
    category: str
    reason: str


def _cheapest(parts: list[Part]) -> Part:
    return min(parts, key=lambda p: p.price)


def _check_socket(picks: dict[str, Part], catalog: Catalog, swaps: list[Swap]) -> None:
    cpu, mobo = picks["cpu"], picks["motherboard"]
    if cpu.socket == mobo.socket:
        return
    candidates = [m for m in catalog.category("motherboard") if m.socket == cpu.socket]
    if not candidates:
        raise ValueError(f"No motherboard in catalog matches CPU socket {cpu.socket}")
    new_mobo = _cheapest(candidates)
    picks["motherboard"] = new_mobo
    swaps.append(
        Swap("motherboard", f"Motherboard swapped to {new_mobo.name} — socket didn't match the {cpu.name}")
    )


def _check_ram_type(picks: dict[str, Part], catalog: Catalog, swaps: list[Swap]) -> None:
    ram, mobo = picks["ram"], picks["motherboard"]
    if ram.ram_type == mobo.ram_type:
        return
    candidates = [r for r in catalog.category("ram") if r.ram_type == mobo.ram_type]
    if not candidates:
        raise ValueError(f"No RAM in catalog matches motherboard type {mobo.ram_type}")
    new_ram = _cheapest(candidates)
    picks["ram"] = new_ram
    swaps.append(
        Swap("ram", f"RAM swapped to {new_ram.name} — {mobo.name} needs {mobo.ram_type}")
    )


def _check_psu_wattage(picks: dict[str, Part], catalog: Catalog, swaps: list[Swap]) -> None:
    cpu, gpu, psu = picks["cpu"], picks["gpu"], picks["psu"]
    required = PSU_HEADROOM * (cpu.tdp + gpu.tdp)
    if psu.wattage >= required:
        return
    candidates = [p for p in catalog.category("psu") if p.wattage >= required]
    if not candidates:
        raise ValueError(f"No PSU in catalog covers required wattage {required:.0f}W")
    new_psu = _cheapest(candidates)
    picks["psu"] = new_psu
    swaps.append(
        Swap("psu", f"PSU upgraded to {new_psu.wattage}W — {gpu.name} needed more headroom")
    )


def _check_gpu_clearance(picks: dict[str, Part], catalog: Catalog, swaps: list[Swap]) -> None:
    gpu, case = picks["gpu"], picks["case"]
    if gpu.length_mm <= case.max_gpu_length_mm:
        return
    candidates = [c for c in catalog.category("case") if c.max_gpu_length_mm >= gpu.length_mm]
    if not candidates:
        raise ValueError(f"No case in catalog fits GPU length {gpu.length_mm}mm")
    new_case = _cheapest(candidates)
    picks["case"] = new_case
    swaps.append(
        Swap("case", f"Case swapped to {new_case.name} — {gpu.name} needed more clearance")
    )


def validate_and_fix(picks: dict[str, Part], catalog: Catalog) -> tuple[dict[str, Part], list[Swap]]:
    """Run all compatibility checks in spec order, auto-swapping failures."""
    fixed = dict(picks)
    swaps: list[Swap] = []
    _check_socket(fixed, catalog, swaps)
    _check_ram_type(fixed, catalog, swaps)
    _check_psu_wattage(fixed, catalog, swaps)
    _check_gpu_clearance(fixed, catalog, swaps)
    return fixed, swaps
