# Cách diễn đạt của báo cáo

Báo cáo dành cho người mới tìm hiểu Android nhưng vẫn phải giữ đúng ý nghĩa kỹ thuật. Văn phong cần rõ ràng, có chủ thể và có bằng chứng; không dùng giọng quảng cáo hoặc dịch từng cụm từ tiếng Anh.

## Nguyên tắc biên tập

1. Nói rõ đã làm gì, với bản nào, rồi mới nêu tên cơ chế. Ví dụ: “Cài cùng một APK, so sánh khi chưa và đã biên dịch theo profile” dễ theo dõi hơn “đánh giá hai trạng thái ART”.
2. Giải thích chữ viết tắt khi người đọc gặp lần đầu. Chỉ giữ tiếng Anh khi đó là tên công cụ, thuật ngữ cần đối chiếu tài liệu hoặc mã lệnh.
3. Mỗi câu tập trung vào một ý. Một đoạn giải thích một bước, một kết quả hoặc một giới hạn. Tránh dồn cách đo và sáu tỷ lệ phần trăm vào cùng một câu.
4. Dùng động từ có chủ thể: “nhóm đo lại”, “Android biên dịch”, “R8 sắp xếp mã”. Hạn chế những cụm trừu tượng như “hiệu ứng được đánh giá” khi có thể nói trực tiếp.
5. Lần đầu nói bằng lời dễ hiểu; những lần sau mới dùng tên rút gọn. Không bỏ độ chính xác để đổi lấy câu ngắn.
6. Không suy diễn thêm hiệu quả. Giữ nguyên dữ liệu, các lần thử chưa đạt, sự khác nhau giữa các bộ Baseline và giới hạn một điện thoại.
7. Giữ giọng báo cáo: dùng “ứng dụng”, “đợt đo”, “lần mở”; không đổi sang văn nói suồng sã. Các tên tệp và log vẫn phải chính xác.

## Một số cách thay cụm từ

| Cụm gây khó đọc | Cách diễn đạt trong bản sửa |
|---|---|
| Khởi động lạnh | Dừng tiến trình ứng dụng cũ rồi mở lại; giải thích cold start một lần |
| Hai trạng thái ART của cùng APK | Cùng bản ứng dụng, khác cách Android chuẩn bị mã |
| Cửa sổ hiển thị ban đầu | Thu gần lúc xuất hiện khung hình đầu tiên; nêu rõ vẫn có độ trễ lưu |
| Đảo thứ tự khối | Đo lại theo thứ tự F–E–E–F; mỗi nhóm gồm năm lần mở |
| Cấu hình tối ưu nền | Các thiết lập tối ưu khác được giữ giống nhau |
| Lợi ích mô tả được lặp lại | Trung vị giảm ở cả hai đợt, nhưng mức giảm khác nhau |
| Bằng chứng tích hợp | Kiểm tra profile trong APK, log cài và DEX đầu ra |

Sau khi sửa nội dung phải dựng lại cả sơ đồ, bảng, Word và PDF; không để hình vẫn dùng các cụm từ đã bỏ trong phần văn bản. Rà lại những câu có nhiều thuật ngữ đứng sát nhau và kiểm tra người đọc đã được giải thích từng thuật ngữ trước đó hay chưa.
