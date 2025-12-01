from sqlalchemy import Column, String, DateTime, Integer, func

from storage.db import Base

class RespondedVacancy(Base):
    __tablename__ = "responded"

    vacancy_id = Column(String, nullable=False, primary_key=True)
    status = Column(Integer, nullable=False)
    data = Column(String)
    created_at = Column(DateTime, server_default=func.current_timestamp())
