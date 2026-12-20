# Xác nhận Baseline Profile và Startup Profile

Cold start khi chưa đăng nhập; thiết bị vivo/PD2361/PD2361:16/BP2A.250605.031.A3/compiler260723204753:user/release-keys; thứ tự F1-E1-E2-F2.
Mỗi khối 5 lần, gộp 10 lần/cấu hình; không build giữa các khối; giữ đủ mọi quan sát.

| Cấu hình | TTID trung vị (ms) | TTFD trung vị (ms) |
|---|---:|---:|
| E | 607.434 | 692.683 |
| F | 538.499 | 622.216 |

E/F: cùng mã app, lazy, R8 và đầu vào Baseline. Cài mới, cài Baseline rồi biên dịch speed-profile; F bật thêm Startup Profile. Macrobenchmark compilation.enabled=false giữ trạng thái đã chuẩn bị; xem external-compilation.log và dexopt-before.txt từng khối.

**Điều kiện riêng của máy này:** Trước mỗi nhóm lượt đo, mở app để công cụ chuẩn bị có thể chạy; xóa profile và mã biên dịch bằng compile --reset, rồi chuẩn bị lại cấu hình D/E/F. Xóa bộ đệm đồ họa một lần trước nhóm; không xóa lại giữa các lượt trong nhóm (dropShaders.enable=false). Các lượt sau có thể dùng lại bộ đệm này. Cả D/E/F đều theo cùng quy trình. Không gộp số liệu hoặc so sánh trực tiếp với phiên cũ dùng cách xóa bộ đệm khác.

| So sánh | Ý nghĩa | TTID thay đổi | TTFD thay đổi |
|---|---|---:|---:|
| E/F | Bổ sung Startup Profile | -11.35% | -10.17% |

Dấu âm = thời gian giảm; dấu dương = thời gian tăng. So sánh trung vị, không phải mọi lần đều nhanh/chậm hơn.

| APK | Byte | SHA-256 |
|---|---:|---|
| E | 2746797 | B2664DB3008B69EF71042E20340A12F1B67F72A8B992D10708BADCBD21359CCF |
| F | 2845159 | B92C7C1768E02A2485E429869BE89FA649B09034F183D0E332D4C76CA9763A67 |

| Cấu hình | Chỉ số | n | Trung bình (ms) | Nhỏ nhất (ms) | Lớn nhất (ms) |
|---|---|---:|---:|---:|---:|
| E | TTID | 10 | 591.498 | 480.013 | 668.974 |
| E | TTFD | 10 | 669.653 | 552.477 | 745.303 |
| F | TTID | 10 | 559.715 | 474.194 | 731.191 |
| F | TTFD | 10 | 640.951 | 543.105 | 827.104 |

Đo trên một thiết bị thật; chưa khái quát sang các điện thoại khác. Chưa thiết lập ý nghĩa thống kê.
Việc Startup Profile được áp dụng được kiểm tra độc lập bằng metadata R8 và SHA-256 DEX, xem startup-verification.json.
