from planners import Planner
from problems import ResourceType
from simulator import EventType
import math


class SmartPlanner(Planner):
    """
    SmartPlanner v2
    ---------------
    PLAN:
      - INTAKE can only be scheduled from now + 24h onward.
      - Hourly capacity: 08-17 inclusive -> 4; otherwise -> 1.
      - Find the first hour with free capacity and distribute admissions
        evenly within that hour.
      - Replanning is restricted to reduce NERV:
           * if the advancement is >= 336h (two weeks) -> always replan
             (0 NERV)
           * otherwise, only if the advancement is
             >= MIN_GAIN_FOR_REPLAN (default 48h)
        Replanning can be disabled entirely with allow_replanning=False.

    SCHEDULE:
      - Schedule one week ahead:
           t+158 (08:00 next week): OR=5, A_BED=30, B_BED=40, INTAKE=4, ER=9
           t+168 (18:00 next week): OR=1, INTAKE=1
    """

    def __init__(self, min_gain_for_replan_hours: int = 48, allow_replanning: bool = True):
        super().__init__()
        self._planned_time = {}   # case_id -> planned_time
        self._hourly_usage = {}   # hour_index(int) -> admissions in that hour
        self.MIN_ADVANCE_FOR_ZERO_NERV = 168 * 2  # 336h
        self.MIN_GAIN_FOR_REPLAN = int(min_gain_for_replan_hours)
        self.ALLOW_REPLAN = bool(allow_replanning)

    @staticmethod
    def _earliest_legal(now: float) -> float:
        return now + 24.0

    @staticmethod
    def _hour_index(t: float) -> int:
        return int(math.floor(t + 1e-9))

    @staticmethod
    def _tod(hour_index: int) -> int:
        return hour_index % 24

    def _capacity_of_hour(self, hour_index: int) -> int:
        tod = self._tod(hour_index)
        if 8 <= tod <= 17:
            return 4
        return 1

    def _next_slot_at_or_after(self, start_time: float) -> float:
        h = self._hour_index(start_time)
        while True:
            cap = self._capacity_of_hour(h)
            used = self._hourly_usage.get(h, 0)
            if used < cap:
                frac = used / cap
                t_candidate = max(start_time, float(h) + frac)
                if t_candidate - h >= 1.0:
                    h += 1
                    continue
                self._hourly_usage[h] = used + 1
                return round(t_candidate, 2)
            h += 1

    def report(self, case_id, element, timestamp, resource, lifecycle_state, data=None):
        # Clear planned state when a case is closed.
        if lifecycle_state == EventType.COMPLETE_CASE and case_id in self._planned_time:
            self._planned_time.pop(case_id, None)

    def plan(self, cases_to_plan, cases_to_replan, simulation_time):
        decisions = []
        earliest = self._earliest_legal(simulation_time)

        # Newly admitted cases.
        for cid in cases_to_plan:
            t = self._next_slot_at_or_after(earliest)
            decisions.append((cid, t))
            self._planned_time[cid] = t

        # Replanning, if enabled.
        if self.ALLOW_REPLAN:
            for cid in cases_to_replan:
                prev = self._planned_time.get(cid, None)
                t_candidate = self._next_slot_at_or_after(earliest)
                if prev is None:
                    decisions.append((cid, t_candidate))
                    self._planned_time[cid] = t_candidate
                    continue
                gain = prev - t_candidate  # positive means earlier
                if gain >= self.MIN_ADVANCE_FOR_ZERO_NERV or gain >= self.MIN_GAIN_FOR_REPLAN:
                    decisions.append((cid, t_candidate))
                    self._planned_time[cid] = t_candidate
                # Otherwise, keep the existing plan to reduce NERV.

        return decisions

    def schedule(self, simulation_time):
        day_start_next_week = simulation_time + 158  # 08:00 next week
        eve_start_next_week = simulation_time + 168  # 18:00 next week
        return [
            (ResourceType.OR, day_start_next_week, 5),
            (ResourceType.A_BED, day_start_next_week, 30),
            (ResourceType.B_BED, day_start_next_week, 40),
            (ResourceType.INTAKE, day_start_next_week, 4),
            (ResourceType.ER_PRACTITIONER, day_start_next_week, 9),
            (ResourceType.OR, eve_start_next_week, 1),
            (ResourceType.INTAKE, eve_start_next_week, 1),
        ]
