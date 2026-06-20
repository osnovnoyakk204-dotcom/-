from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False)
    full_name = Column(String, nullable=True)
    city = Column(String, nullable=True)
    phone_number = Column(String, unique=True, nullable=True)
    is_verified = Column(Boolean, default=False)
    status = Column(String, default='unverified')  # Possible values: unverified, pending, verified, premium
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, status={self.status})>"