import uuid
from datetime import datetime

from typing import TYPE_CHECKING
from production_rag.db import Base
from sqlalchemy import UUID, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from production_rag.models.user import User

class Documents(Base):
    __tablename__ = "documents"

    id : Mapped[uuid.UUID] = mapped_column(UUID,primary_key=True, default=uuid.uuid4)
    filename : Mapped[str] = mapped_column(nullable=False)
    file_path : Mapped[str] = mapped_column(nullable=False)
    content_type : Mapped[str]
    createdAt : Mapped[datetime] = mapped_column(DateTime, default=func.now()) 
    updatedAt : Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())

    user_id : Mapped[uuid.UUID] = mapped_column(ForeignKey("user.id"))
    user : Mapped["User"] = relationship(back_populates="files")