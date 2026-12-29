from . import harder, newtypes as N, placement as P
from .ours import OURS

HARD = {"seating": P.seating, "scheduling": P.scheduling, "blood": harder.blood, "direction": harder.direction,
        "coding": harder.coding, "series": harder.series, "calendar": harder.calendar, "arith": harder.arith}
NEW = {"floors": P.floors, "race": P.race, "matching": P.matching}
for f in ("truth_tellers culprit syllogism inequality shuffle_track machine_steps counter_walk toggles sequence_scan dictionary_order "
          "venn queue tournament arrangements probability divisibility dice painted_cube shortest_route scale_balance two_unknowns digits "
          "new_operator number_grid work_rate motion common_slot project_plan").split():
    NEW[f] = getattr(N, f)
NEW.update(OURS)
# Never trained on during experiments; they stand in for the organisers' undisclosed puzzle types.
WITHHELD = ["truth_tellers", "machine_steps", "dice", "project_plan", "scale_balance", "sequence_scan", "floors", "venn"]
