from flask import Flask
from flask_cors import CORS
import database
import routes

app = Flask(__name__)

# CORS 설정 (개발 환경에서 프론트엔드 허용)
CORS(app, origins=["http://localhost:5173", "http://127.0.0.1:5173"])

# 데이터베이스 초기화
database.init_db()

# 라우트 등록
routes.register_routes(app)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
