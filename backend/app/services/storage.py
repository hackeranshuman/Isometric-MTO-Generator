"""In-memory job storage."""

from typing import Dict, Optional

from app.models.job import Job


class JobStorage:
    def __init__(self) -> None:
        self._jobs: Dict[str, Job] = {}

    def save(self, job: Job) -> Job:
        self._jobs[job.job_id] = job
        return job

    def get(self, job_id: str) -> Optional[Job]:
        return self._jobs.get(job_id)

    def delete(self, job_id: str) -> bool:
        if job_id in self._jobs:
            del self._jobs[job_id]
            return True
        return False

    def list_all(self) -> list[Job]:
        return list(self._jobs.values())


storage = JobStorage()
