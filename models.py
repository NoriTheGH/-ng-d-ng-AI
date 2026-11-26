from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from datetime import datetime
from database import Base

class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String, nullable=False)
    product_description = Column(Text, nullable=False)
    priority = Column(String, nullable=False)       
    status = Column(String, default="Pending")      

class OrderLog(Base):
    __tablename__ = "order_logs"

    log_id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.order_id", ondelete="CASCADE"))
    email_content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now)