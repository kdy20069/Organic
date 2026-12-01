import sys, re, fitz
PDF_PATH = "report/report.pdf"
def main():
    doc = fitz.open(PDF_PATH)
    n_pages = doc.page_count
    full = "\n".join(doc[i].get_text("text") for i in range(n_pages))
    images = sum(len(doc[i].get_images(full=True)) for i in range(n_pages))
    end_of_file = full.count("End of file")
    print(f"[총 페이지 수] {n_pages} (20 이하: {'OK' if n_pages <= 20 else 'NG'})")
    print(f"[이미지 수] {images}장 (7 이상: {'OK' if images >= 7 else 'NG'})")
    print(f"[End of file] {end_of_file}건 (0건: {'OK' if end_of_file == 0 else 'NG'})")

    start = full.find("실제 routes.json 파싱 결과")
    end = full.find("2.2 SynthEx (LLM 에이전트")
    if start == -1 or end == -1:
        print("[2.1장 비교표 전후 텍스트 미감지]")
        return
    print("[2.1장 비교표 전후 텍스트]")
    print(full[start:end].strip())
if __name__ == "__main__":
    main()
