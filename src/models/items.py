from sqlalchemy import Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import relationship
from . import Base

class Item(Base):
    __tablename__ = 'items'

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    price = Column(Float)
    seller_id = Column(Integer, ForeignKey('users.id'))
    category = Column(String)
    game = Column(String)

    seller = relationship("User", back_populates="items")

    def __repr__(self):
        return f"<Item(name={self.name}, price={self.price}, seller_id={self.seller_id})>"