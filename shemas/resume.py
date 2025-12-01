from pydantic import BaseModel

class CreateResumeRequest(BaseModel):
    entry_point: str  # "default", "vacancy_response", ...
    lat: float | None = None
    lng: float | None = None
    vacancy_id: int | None = None
    additional_properties: dict | None = None
    clone_resume_id: str | None = None
    update_profile: bool | None = None
