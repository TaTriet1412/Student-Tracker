# Data models for system

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

def calculate_average(math: float, literature: float, english: float) -> float:
    # Calculate the average score of 3 subjects
    return round((math+literature+english)/3, 2)

def classify_rank(average: float) -> str:
    # Classify the rank based on the average score
    if average >= 8.0:
        return "Giỏi"
    elif average >= 6.5:
        return "Khá"
    elif average >= 5.0:
        return "Trung bình"
    else:
        return "Yếu"

def validate_score(score: float, subject_name: str) -> float:
    #Validate a score in range [0,10]
    if not isinstance(score, (int, float)):
        raise ValueError(f"Điểm {subject_name} phải là số.")
    value = float(score)
    if value < 0.0 or value > 10.0:
        raise ValueError(f"Điểm {subject_name} phải nằm trong khoảng 0 đến 10.")
    return round(value, 2)

@dataclass
class Student:
    name: str
    age_or_class: str
    math: float
    literature: float
    english: float
    session: str = "Buổi 1"
    id: Optional[int] = None

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        self.age_or_class = str(self.age_or_class).strip()
        self.session = self.session.strip() or "Buổi 1"

        if not self.name:
            raise ValueError("Tên học sinh không được để trống")
        if not self.age_or_class:
            raise ValueError("Tuổi hoặc lớp không được để trống")
        
        self.math = validate_score(self.math, "Toán")
        self.literature = validate_score(self.literature, "Văn")
        self.english = validate_score(self.english, "Anh")

    @property
    def average(self) -> float:
        return calculate_average(self.math,self.literature,self.english)

    @property
    def rank(self) -> str:
        return classify_rank(self.average)

    def to_tuple(self) -> tuple:
        return (
            self.id if self.id is not None else "",
            self.name,
            self.age_or_class,
            self.session,
            f"{self.math:.2f}",
            f"{self.literature:.2f}",
            f"{self.english:.2f}",
            self.rank
        )