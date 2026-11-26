import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


train_data = [
    ("Giao gấp trong ngày, khách hàng VIP đặt laptop gaming", "High"),
    ("Cần giao hỏa tốc ngay lập tức, thiết bị y tế khẩn cấp", "High"),
    ("Đơn hàng giá trị cao, điện thoại iPhone giao gấp hôm nay", "High"),
    ("Khách cần gấp cho sự kiện ngày mai, ưu tiên xử lý", "High"),
    ("Đặt mua áo thun và quần jean, giao hàng tiêu chuẩn", "Medium"),
    ("Mua sách giáo khoa và đồ dùng học tập giao trong tuần", "Medium"),
    ("Đơn hàng mỹ phẩm bình thường, giao giờ hành chính", "Medium"),
    ("Tai nghe bluetooth giao hàng bình thường", "Medium"),
    ("Phụ kiện ốp lưng điện thoại, không cần gấp", "Low"),
    ("Sticker trang trí giá rẻ, lúc nào giao cũng được", "Low"),
    ("Dây buộc tóc và kẹp giấy, giao chậm tiết kiệm", "Low"),
    ("Hàng khuyến mãi tặng kèm, không gấp", "Low"),
]

descriptions = [item[0] for item in train_data]
priorities = [item[1] for item in train_data]

model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("clf", LogisticRegression())
])

model.fit(descriptions, priorities)

with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Đã train và lưu thành công file model.pkl!")