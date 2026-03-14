from dataclasses import dataclass


@dataclass
class UserProfile:
    name: str
    age: int
    weight: float
    height: float
    daily_step_goal: int = 10000

    def __post_init__(self):

        if not self.name.strip():
            raise ValueError("Name cannot be empty")

        if self.age <= 0 or self.age > 120:
            raise ValueError("Invalid age")

        if self.weight <= 0:
            raise ValueError("Weight must be positive")

        if self.height <= 0:
            raise ValueError("Height must be positive")


@dataclass
class ActivitySession:
    activity_name: str
    duration_minutes: int
    met_value: float

    def __post_init__(self):

        if not self.activity_name.strip():
            raise ValueError("Activity name cannot be empty")

        if self.duration_minutes <= 0:
            raise ValueError("Duration must be positive")

        if self.met_value < 1 or self.met_value > 20:
            raise ValueError("Invalid MET value")