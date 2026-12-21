# External API client for importing sample student data

from __future__ import annotations

import json
import random
import urllib.error
import urllib.request
from typing import List

from src.models import Student

DEFAULT_API_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_sample_students_from_api(
    limit: int = 5,
    session: str = "Buổi API",
    timeout: float = 8.0,
    api_url: str = DEFAULT_API_URL,
) -> List[Student]:
    """Fetch sample user profiles from a public REST API and convert to Students.

    Raises:
        RuntimeError: If the network request fails or returns invalid data.
    """
    request = urllib.request.Request(
        api_url,
        headers={"User-Agent": "StudentTracker/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw_data = response.read().decode("utf-8")
            payload = json.loads(raw_data)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        raise RuntimeError(f"Không thể tải dữ liệu từ API: {exc}") from exc

    if not isinstance(payload, list):
        raise RuntimeError("Dữ liệu trả về từ API không đúng định dạng danh sách.")

    sample_classes = ["6A1", "7A2", "8A1", "9A3", "10A1"]
    students: List[Student] = []

    for index, item in enumerate(payload[:limit]):
        name = str(item.get("name", f"Học sinh {index + 1}")).strip()
        age_or_class = sample_classes[index % len(sample_classes)]
        math = round(random.uniform(4.5, 9.8), 1)
        literature = round(random.uniform(4.5, 9.8), 1)
        english = round(random.uniform(4.5, 9.8), 1)
        students.append(
            Student(
                name=name,
                age_or_class=age_or_class,
                session=session,
                math=math,
                literature=literature,
                english=english,
            )
        )

    return students

