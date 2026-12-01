import sys
import importlib

# 1. Đang chạy bằng Python nào? Phải nằm trong thư mục .venv
print("Python:", sys.version.split()[0])
print("Đường dẫn:", sys.executable)
if ".venv" not in sys.executable:
    print("CẢNH BÁO: không chạy trong .venv, hãy kích hoạt venv rồi chạy lại")

# 2. Thử import từng thư viện và in phiên bản
modules = ["numpy", "pandas", "scipy", "matplotlib", "sklearn"]
for name in modules:
    try:
        module = importlib.import_module(name)
        print(f"{name}: {module.__version__}")
    except ImportError as error:
        print(f"{name}: LỖI, không import được ({error})")