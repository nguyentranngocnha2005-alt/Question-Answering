# Question Answering đa chủ đề

## 1. Giới thiệu
Đây là hệ thống hỏi đáp (Question Answering - QA) dạng website, cho phép người dùng nhập câu hỏi bằng tiếng Việt hoặc tiếng Anh. Hệ thống tìm các trang Wikipedia liên quan, sau đó dùng mô hình hỏi đáp trích xuất để chọn câu trả lời từ nội dung trang.

## 2. Công nghệ
- Python
- Hugging Face Transformers
- Mô hình `mrm8488/bert-multi-cased-finetuned-xquadv1`
- Wikipedia API để tìm và lấy văn bản nguồn
- Gradio để tạo giao diện web

## 3. Cấu trúc thư mục
```text
Question-Answering/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── README.md
└── results/
    └── README.md
```

## 4. Cài đặt và chạy trên máy tính
Yêu cầu Python 3.9 trở lên và kết nối Internet.

```bash
python -m venv .venv
```

Kích hoạt môi trường:
- Windows: `.venv\\Scripts\\activate`
- macOS/Linux: `source .venv/bin/activate`

Cài thư viện và chạy:
```bash
pip install -r requirements.txt
python app.py
```

Sau khi chạy, Gradio hiển thị địa chỉ website trong terminal. Lần chạy đầu tiên có thể cần tải mô hình từ Hugging Face.

## 5. Chạy trên Google Colab
1. Tải `app.py` và `requirements.txt` lên Colab hoặc clone repository.
2. Chạy `!pip install -r requirements.txt`.
3. Chạy `!python app.py`.
4. Mở liên kết Gradio được in ra để sử dụng website.

## 6. Nguồn dữ liệu
Hệ thống không sử dụng một tệp CSV cố định. Nội dung được truy xuất trực tiếp từ Wikipedia thông qua Wikipedia API tại thời điểm người dùng đặt câu hỏi. Vì vậy, thư mục `data/` mô tả nguồn dữ liệu và cách truy xuất, không chứa bộ dữ liệu MEBench.

## 7. Giới hạn cần nêu trong báo cáo
- Đây là hệ thống **truy xuất + hỏi đáp trích xuất (extractive QA)**, không phải mô hình sinh câu trả lời tự do như ChatGPT.
- Câu trả lời chỉ dựa trên văn bản Wikipedia được truy xuất; các chủ đề không có nội dung phù hợp có thể không được trả lời.
- Mô hình có thể hoạt động không đồng đều giữa tiếng Việt và tiếng Anh.
- Điểm `score` do mô hình trả về không phải xác suất được hiệu chuẩn về độ đúng.
- Repository này chứa mã nguồn website QA đa chủ đề; nó **chưa phải** một bản thực nghiệm MEBench và chưa có bảng đánh giá EM/F1 trên tập kiểm thử gán nhãn.

## 8. Gợi ý thực nghiệm
Nên chuẩn bị một tập câu hỏi kiểm thử có câu trả lời chuẩn, chạy hệ thống trên từng câu, lưu câu trả lời dự đoán và nguồn tham khảo, sau đó đánh giá thủ công hoặc tính Exact Match/F1. Không ghi số liệu đánh giá vào báo cáo nếu chưa thực sự chạy thí nghiệm.

## 9. Tài liệu tham khảo
- Hugging Face model: https://huggingface.co/mrm8488/bert-multi-cased-finetuned-xquadv1
- Wikipedia API: https://www.mediawiki.org/wiki/API:Main_page
- Gradio: https://www.gradio.app/
