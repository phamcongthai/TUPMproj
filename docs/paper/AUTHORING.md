# Biên soạn và tái tạo báo cáo

Bản thảo: [report.md](report.md). Bản xem nhanh: [report.html](report.html). Kết quả Word và PDF nằm trong `build/artifacts/`, tên `bao-cao-baseline-startup-food-app`.

Đây là báo cáo nghiên cứu trường hợp, không phải bài báo đã qua phản biện. Bìa để trống thông tin nhóm, học phần và giảng viên để nhóm điền đúng. Hai README của tài liệu học Android không bị sửa.

## Các công cụ đã tham khảo

Đối chiếu tài liệu các repo ngày 08/11/2026:

| Công cụ | Phần phù hợp với báo cáo này | Lựa chọn triển khai |
|---|---|---|
| [GPT Researcher](https://github.com/assafelovic/gpt-researcher), [local documents](https://docs.gptr.dev/docs/gpt-researcher/context/local-docs) | Tổng hợp nguồn web và tài liệu cục bộ | Có ích khi cần tìm thêm tài liệu; không cần chạy một hệ thống nghiên cứu mới để tính lại CSV sẵn có |
| [Stanford STORM](https://github.com/stanford-oval/storm) | Khảo sát chủ đề từ nhiều góc nhìn, xây dựng bài tổng quan có trích dẫn | Tham khảo cách đặt câu hỏi; báo cáo thực nghiệm vẫn phải dựa vào mã và dữ liệu Food App |
| [OpenDraft](https://github.com/federicodeponte/opendraft) | Quy trình soạn bản thảo học thuật, kiểm tra DOI và xuất tài liệu | Kiểm tra DOI không chứng minh một nguồn hỗ trợ đúng phát biểu; tài liệu Android chính thức cũng không cần có DOI |
| [PaperKit](https://github.com/peternicholls/PaperKit) | Tách bản thảo, nguồn tham khảo, bằng chứng và bước rà soát; quy trình LaTeX/PDF | Tham khảo cách tổ chức và kiểm tra; không cài toàn bộ framework hoặc sử dụng pipeline agent của repo |

Không công cụ nào trong bốn repo được chạy để tự sinh kết quả thực nghiệm. Báo cáo hiện tại được biên soạn trực tiếp từ mã, CSV/JSON và tài liệu Android; dùng `python-docx` tạo Word, Microsoft Word xuất PDF. Các công cụ AI khác không bảo đảm văn phong tự nhiên hoặc kết luận đúng chỉ vì chúng có nhiều agent.

Sơ đồ dùng **mingrammer/diagrams** thật, không phải ảnh AI hoặc một bản Graphviz thay thế được gắn tên thư viện. Matplotlib vẽ mọi quan sát từ CSV; vạch ngang là trung vị, không phải khoảng tin cậy. SVG được lưu để chỉnh và PNG độ phân giải cao được nhúng vào Word.

## Dựng lại

Cần Python 3.12, các gói trong `requirements.txt`, Graphviz `dot` trong PATH và Microsoft Word trên Windows để xuất PDF. Bộ Python/Graphviz cục bộ dưới `build/guide-tools/` được script nhận diện nếu còn tồn tại; chúng không nằm trong Git.

```powershell
python -m pip install -r docs/paper/requirements.txt
python docs/paper/build_figures.py
python docs/paper/build_report.py
powershell -NoProfile -ExecutionPolicy Bypass -File docs/paper/export_pdf.ps1
```

`export_pdf.ps1` chỉ mở tài liệu được chỉ định, cập nhật mục lục, phân trang, lưu và xuất PDF bằng một phiên Word ẩn. Nó không thao tác điện thoại và không chạy benchmark. Có thể tự mở Word, cập nhật mục lục và chọn Export PDF nếu không dùng script.

## Chỉnh nội dung

Quy tắc diễn đạt và các ví dụ đã biên tập được ghi tại [VIETNAMESE_STYLE.md](VIETNAMESE_STYLE.md). Bản sửa dùng cách diễn đạt tiếng Việt, giải thích thuật ngữ trước khi dùng; không thay đổi số liệu hoặc phạm vi kết luận.

Sửa `report.md` rồi dựng lại. Dấu `<!-- page -->` là ranh giới trang được thiết kế cho bản A4; sau khi bổ sung nhiều nội dung cần kiểm tra lại phân trang. Những bảng `{{TABLE:...}}` lấy số liệu từ `verified-statistics.json`, được tạo lại và đối chiếu CSV gốc bởi `build_figures.py`.

Sau khi sửa trực tiếp Word, lưu thành bản riêng để tránh bị ghi đè khi dựng lại. Các số Baseline và Startup thuộc các phiên riêng, không cộng hoặc thay bằng số lịch sử tổng hợp A/E. Nhóm cần kiểm tra nội dung, giải thích được phương pháp và tuân thủ quy định sử dụng AI của học phần.
