"""Start PlantCare AI:  python backend/run.py"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    # 127.0.0.1 means only this computer can open the application.
    app.run(host="127.0.0.1", port=5000)
