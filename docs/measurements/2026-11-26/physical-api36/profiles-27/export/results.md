# Xác nhận Baseline Profile và Startup Profile

Cold start khi chưa đăng nhập; thiết bị vivo/PD2361/PD2361:16/BP2A.250605.031.A3/compiler260723204753:user/release-keys; thứ tự D1-E1-F1-F2-D2-E2-E3-F3-D3.
Mỗi khối 3 lần, gộp 9 lần/cấu hình; không build giữa các khối; giữ đủ mọi quan sát.

| Cấu hình | TTID trung vị (ms) | TTFD trung vị (ms) |
|---|---:|---:|
| D | 526.390 | 657.924 |
| E | 493.986 | 561.734 |
| F | 494.403 | 563.407 |

D: lazy + R8, cùng APK E; cài mới và chuẩn bị verify (không AOT).
E/F: cùng mã app, lazy, R8 và đầu vào Baseline. Cài mới, cài Baseline rồi biên dịch speed-profile; F bật thêm Startup Profile. Macrobenchmark compilation.enabled=false giữ trạng thái đã chuẩn bị; xem external-compilation.log và dexopt-before.txt từng khối.

**Điều kiện riêng của máy này:** Trước mỗi nhóm lượt đo, mở app để công cụ chuẩn bị có thể chạy; xóa profile và mã biên dịch bằng compile --reset, rồi chuẩn bị lại cấu hình D/E/F. Xóa bộ đệm đồ họa một lần trước nhóm; không xóa lại giữa các lượt trong nhóm (dropShaders.enable=false). Các lượt sau có thể dùng lại bộ đệm này. Cả D/E/F đều theo cùng quy trình. Không gộp số liệu hoặc so sánh trực tiếp với phiên cũ dùng cách xóa bộ đệm khác.

| So sánh | Ý nghĩa | TTID thay đổi | TTFD thay đổi |
|---|---|---:|---:|
| D/E | Biên dịch theo Baseline Profile | -6.16% | -14.62% |
| E/F | Bổ sung Startup Profile | +0.08% | +0.30% |

Dấu âm = thời gian giảm; dấu dương = thời gian tăng. So sánh trung vị, không phải mọi lần đều nhanh/chậm hơn.

| APK | Byte | SHA-256 |
|---|---:|---|
| E | 2746797 | B2664DB3008B69EF71042E20340A12F1B67F72A8B992D10708BADCBD21359CCF |
| F | 2845159 | B92C7C1768E02A2485E429869BE89FA649B09034F183D0E332D4C76CA9763A67 |

| Cấu hình | Chỉ số | n | Trung bình (ms) | Nhỏ nhất (ms) | Lớn nhất (ms) |
|---|---|---:|---:|---:|---:|
| D | TTID | 9 | 547.415 | 489.779 | 621.535 |
| D | TTFD | 9 | 678.333 | 616.714 | 770.829 |
| E | TTID | 9 | 518.350 | 465.003 | 581.357 |
| E | TTFD | 9 | 584.226 | 521.595 | 642.000 |
| F | TTID | 9 | 507.024 | 456.683 | 580.587 |
| F | TTFD | 9 | 574.259 | 531.667 | 652.416 |

Đo trên một thiết bị thật; chưa khái quát sang các điện thoại khác. Chưa thiết lập ý nghĩa thống kê.
D/E kiểm soát cùng APK nhưng compilation có thể sử dụng cả profile thư viện; không quy hết cho riêng quy tắc app.
Việc Startup Profile được áp dụng được kiểm tra độc lập bằng metadata R8 và SHA-256 DEX, xem startup-verification.json.
