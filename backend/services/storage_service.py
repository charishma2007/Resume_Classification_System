import json
import os
import uuid
import datetime
from pathlib import Path
from typing import Dict, Optional, Any, List

class InMemoryStorage:
    def __init__(self):
        self.bulk_batches: Dict[str, Dict[str, Any]] = {}
        self.job_screenings: Dict[str, Dict[str, Any]] = {}
        self.candidates: Dict[str, Dict[str, Any]] = {}

    def save_bulk_batch(self, batch_data: Dict[str, Any]) -> str:
        batch_id = batch_data.get("batch_id") or str(uuid.uuid4())
        batch_data["batch_id"] = batch_id
        if "created_at" not in batch_data:
            batch_data["created_at"] = datetime.datetime.now().isoformat()
        self.bulk_batches[batch_id] = batch_data

        for cand in batch_data.get("candidates", []):
            cand_id = cand.get("candidate_id") or str(uuid.uuid4())
            cand["candidate_id"] = cand_id
            self.candidates[cand_id] = cand

        return batch_id

    def get_bulk_batch(self, batch_id: str) -> Optional[Dict[str, Any]]:
        return self.bulk_batches.get(batch_id)

    def list_bulk_batches(self) -> List[Dict[str, Any]]:
        return list(self.bulk_batches.values())

    def save_job_screening(self, screening_data: Dict[str, Any]) -> str:
        screening_id = screening_data.get("screening_id") or str(uuid.uuid4())
        screening_data["screening_id"] = screening_id
        if "created_at" not in screening_data:
            screening_data["created_at"] = datetime.datetime.now().isoformat()
        self.job_screenings[screening_id] = screening_data

        for cand in screening_data.get("candidates", []):
            cand_id = cand.get("candidate_id") or str(uuid.uuid4())
            cand["candidate_id"] = cand_id
            self.candidates[cand_id] = cand

        return screening_id

    def get_job_screening(self, screening_id: str) -> Optional[Dict[str, Any]]:
        return self.job_screenings.get(screening_id)

    def list_job_screenings(self) -> List[Dict[str, Any]]:
        return list(self.job_screenings.values())

    def get_candidate(self, candidate_id: str) -> Optional[Dict[str, Any]]:
        return self.candidates.get(candidate_id)

    def clear_all(self):
        self.bulk_batches.clear()
        self.job_screenings.clear()
        self.candidates.clear()

storage = InMemoryStorage()
