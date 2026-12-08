import re
import requests
import gradio as gr
from transformers import pipeline
HEADERS = {
    "User-Agent": "QuestionAnsweringStudentProject/1.0 (Educational project)",
    "Accept": "application/json"
}
MODEL_NAME = "mrm8488/bert-multi-cased-finetuned-xquadv1"
WIKI_API = "https://{lang}.wikipedia.org/w/api.php"

qa_pipeline = None

def load_model():
    global qa_pipeline
    if qa_pipeline is None:
        qa_pipeline = pipeline(
            "question-answering",
            model=MODEL_NAME,
            tokenizer=MODEL_NAME
        )
    return qa_pipeline

def choose_language(question: str) -> str:
    # Heuristic: Vietnamese diacritics -> Vietnamese Wikipedia; otherwise English.
    return "vi" if re.search(r"[ăâđêôơưáàảãạấầẩẫậắằẳẵặéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]", question.lower()) else "en"


def search_wikipedia(question: str, lang: str, limit: int = 5):
    params = {
        "action": "query",
        "list": "search",
        "srsearch": question,
        "srlimit": limit,
        "format": "json"
    }

    response = requests.get(
        WIKI_API.format(lang=lang),
        params=params,
        headers=HEADERS,
        timeout=30
    )
    response.raise_for_status()

    return [
        item["title"]
        for item in response.json().get("query", {}).get("search", [])
    ]


def get_page_extract(title: str, lang: str):
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": 1,
        "exsectionformat": "plain",
        "titles": title,
        "format": "json"
    }

    response = requests.get(
        WIKI_API.format(lang=lang),
        params=params,
        headers=HEADERS,
        timeout=30
    )
    response.raise_for_status()

    pages = response.json().get("query", {}).get("pages", {})

    for page in pages.values():
        return page.get("extract", "")

    return ""

def answer_question(question):
    if not question or not question.strip():
        return "Vui lòng nhập câu hỏi.", "", "Chưa có nội dung để xử lý."

    try:
        lang = choose_language(question)
        titles = search_wikipedia(question, lang)
        if not titles:
            return "Không tìm thấy tài liệu phù hợp trên Wikipedia.", "", "Hãy thử diễn đạt câu hỏi khác."

        qa = load_model()
        candidates = []
        for title in titles[:4]:
            context = get_page_extract(title, lang)
            if not context.strip():
                continue
            context = context[:4500]
            try:
                result = qa(question=question, context=context)
                candidates.append((float(result.get("score", 0)), result, title, context))
            except Exception:
                continue

        if not candidates:
            return "Chưa trích xuất được câu trả lời từ tài liệu tìm thấy.", "", "Có thể tài liệu không chứa thông tin cần hỏi."

        score, result, title, context = max(candidates, key=lambda x: x[0])
        answer = result.get("answer", "").strip() or "Không tìm thấy câu trả lời rõ ràng."
        url = f"https://{lang}.wikipedia.org/wiki/" + requests.utils.quote(title.replace(" ", "_"))
        evidence = f"Nguồn: {title}\n\nĐoạn tài liệu được dùng:\n{context[:1800]}"
        status = (
            f"Ngôn ngữ truy xuất: {'Tiếng Việt' if lang == 'vi' else 'Tiếng Anh'} | "
            f"Điểm mô hình: {score:.4f}\n"
            "Lưu ý: điểm mô hình không phải xác suất chắc chắn câu trả lời đúng."
        )
        return answer, url, evidence + "\n\n" + status
    except requests.RequestException as e:
        return "Không thể truy cập Wikipedia. Hãy kiểm tra kết nối Internet.", "", str(e)
    except Exception as e:
        return "Có lỗi khi xử lý câu hỏi.", "", f"{type(e).__name__}: {e}"

with gr.Blocks(title="Question Answering đa chủ đề") as demo:
    gr.Markdown(
        "# HỆ THỐNG QUESTION ANSWERING ĐA CHỦ ĐỀ\n"
        "Đặt câu hỏi bằng tiếng Việt hoặc tiếng Anh. Hệ thống tìm tài liệu trên Wikipedia "
        "rồi trích xuất câu trả lời từ nội dung tìm được."
    )
    question = gr.Textbox(
        label="Nhập câu hỏi",
        placeholder="Ví dụ: Trí tuệ nhân tạo là gì?",
        lines=2
    )
    submit = gr.Button("Tìm câu trả lời", variant="primary")
    answer = gr.Textbox(label="Câu trả lời", lines=3)
    source = gr.Textbox(label="Liên kết nguồn", interactive=False)
    evidence = gr.Textbox(label="Tài liệu đối chiếu và thông tin thực nghiệm", lines=12)
    submit.click(answer_question, inputs=question, outputs=[answer, source, evidence])
    gr.Examples(
        examples=[
            ["Trí tuệ nhân tạo là gì?"],
            ["Python được sử dụng để làm gì?"],
            ["What is climate change?"],
            ["Who developed the theory of relativity?"]
        ],
        inputs=question
    )

if __name__ == "__main__":
    demo.launch(share=True)
