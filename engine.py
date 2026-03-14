from dataclasses import dataclass, field
from typing import List
from models import UserProfile, ActivitySession


@dataclass
class StepTracker:
    steps: int = 0


class MetCalculator:

    def classify_intensity(self, met):

        if met < 3:
            return "LOW"

        elif met <= 6:
            return "MODERATE"

        else:
            return "HIGH"


class CalorieBurn:

    def calculate(self, met, weight, duration_minutes):

        hours = duration_minutes / 60
        return met * weight * hours


@dataclass
class VitalSyncEngine:

    user: UserProfile
    sessions: List[ActivitySession] = field(default_factory=list)
    step_tracker: StepTracker = field(default_factory=StepTracker)
    calorie_calculator: CalorieBurn = field(default_factory=CalorieBurn)
    met_calculator: MetCalculator = field(default_factory=MetCalculator)

    def total_calories(self):

        total = 0

        for s in self.sessions:

            total += self.calorie_calculator.calculate(
                s.met_value,
                self.user.weight,
                s.duration_minutes
            )

        return total

    def average_met(self):

        if not self.sessions:
            return 0

        return sum(s.met_value for s in self.sessions) / len(self.sessions)

    def recovery_advice(self):

        steps = self.step_tracker.steps
        calories = self.total_calories()
        avg_met = self.average_met()

        if steps > 12000 or calories > 800 or avg_met > 6:
            return "Bugün çok aktiftin → Dinlen"

        elif 6000 <= steps <= 12000:
            return "Bugün dengeli → Hafif egzersiz"

        else:
            return "Bugün az hareket ettin → Antrenman önerilir"