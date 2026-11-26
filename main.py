import os
import pickle
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, Security
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from openai import AsyncOpenAI
from dotenv import load_dotenv

from database import engine, SessionLocal, Base
from models import Order, OrderLog
from schemas import OrderCreate, OrderUpdate

load_dotenv()


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Hệ thống Phân loại & Đánh giá Đơn hàng AI")


MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
with open(MODEL_PATH, "rb") as f:
    ai_model = pickle.load(f)


API_KEY = os.getenv("API_KEY", "my-secret-key-123")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != API_KEY:
        raise HTTPException(status_code=403, detail="API Key không hợp lệ hoặc bị thiếu")
    return api_key


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



openai_client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"

)

async def generate_email_task(order_id: int, customer_name: str, product_description: str):
    try:
        response = await openai_client.chat.completions.create(
            model="gemini-3.5-flash",
            messages=[
                {"role": "system", "content": "Bạn là nhân viên chăm sóc khách hàng chuyên nghiệp."},
                {
                    "role": "user",
                    "content": (
                        f"Hãy viết một email ngắn gọn xác nhận đơn hàng ưu tiên cao (High) "
                        f"cho khách hàng {customer_name} với nội dung đơn: '{product_description}'."
                    )
                }
            ]
        )
        email_text = response.choices[0].message.content
    except Exception as e:
        print("CHI TIẾT:", getattr(e, "body", str(e)))
        email_text = f"Lỗi khi gọi AI API: {str(e)}"

    db = SessionLocal()
    try:
        log = OrderLog(order_id=order_id, email_content=email_text)
        db.add(log)
        db.commit()
    finally:
        db.close()


@app.get("/")
async def root():
    return {"message": "Hệ thống phân loại đơn hàng AI đang hoạt động. Truy cập /docs để test."}


@app.post("/orders", dependencies=[Depends(verify_api_key)])
async def create_order(
    order: OrderCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    predicted_priority = ai_model.predict([order.product_description])[0]

    new_order = Order(
        customer_name=order.customer_name,
        product_description=order.product_description,
        priority=predicted_priority,
        status=order.status
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)


    if predicted_priority == "High":
        background_tasks.add_task(
            generate_email_task,
            new_order.order_id,
            new_order.customer_name,
            new_order.product_description
        )

    return new_order


@app.get("/orders", dependencies=[Depends(verify_api_key)])
async def get_orders(db: Session = Depends(get_db)):
    return db.query(Order).all()


@app.get("/orders/{order_id}", dependencies=[Depends(verify_api_key)])
async def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@app.put("/orders/{order_id}", dependencies=[Depends(verify_api_key)])
async def update_order(order_id: int, order_update: OrderUpdate, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order_update.customer_name is not None:
        order.customer_name = order_update.customer_name
    if order_update.product_description is not None:
        order.product_description = order_update.product_description
    if order_update.priority is not None:
        order.priority = order_update.priority
    if order_update.status is not None:
        order.status = order_update.status

    db.commit()
    db.refresh(order)
    return order


@app.delete("/orders/{order_id}", dependencies=[Depends(verify_api_key)])
async def delete_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.order_id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    db.delete(order)
    db.commit()
    return {"message": f"Đã xóa đơn hàng {order_id}"}


@app.get("/order-logs", dependencies=[Depends(verify_api_key)])
async def get_order_logs(db: Session = Depends(get_db)):
    return db.query(OrderLog).all()