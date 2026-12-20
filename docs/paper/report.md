# NGHIÊN CỨU VÀ THỰC NGHIỆM TỐI ƯU HIỆU NĂNG KHỞI ĐỘNG ỨNG DỤNG ANDROID BẰNG BASELINE PROFILES VÀ STARTUP PROFILES TRÊN ỨNG DỤNG ĐẶT ĐỒ ĂN

BÁO CÁO TIỂU LUẬN

Ứng dụng được nghiên cứu: Food App

Nhóm thực hiện: ........................................................

Học phần: ..................................................................

Giảng viên hướng dẫn: ................................................

Thành viên và mã sinh viên: ........................................

Bản thảo ngày 08 tháng 11 năm 2026

<!-- page -->
# Tóm tắt

Người dùng phải chờ một khoảng thời gian từ khi mở ứng dụng đến khi giao diện xuất hiện. Khoảng chờ này phụ thuộc một phần vào cách Android chuẩn bị và chạy mã chương trình. Báo cáo nghiên cứu hai kỹ thuật giúp rút ngắn thời gian mở Food App: Baseline Profiles và Startup Profiles. Baseline Profile giúp Android biên dịch trước một phần mã thường dùng. Startup Profile giúp sắp xếp mã phục vụ khởi động khi tạo tệp cài đặt ứng dụng.

Nhóm đo trên điện thoại Redmi 23124RN87C chạy Android 13, trong trường hợp người dùng chưa đăng nhập. Để đánh giá Baseline Profile, nhóm cài cùng một bản ứng dụng rồi so sánh hai cách chuẩn bị: chưa biên dịch trước mã ứng dụng và đã biên dịch theo profile. Mỗi cách được đo chín lần; trước mỗi lần mở, tiến trình ứng dụng cũ đều được dừng. Kết quả cho thấy trung vị thời gian đến khung hình đầu tiên giảm từ khoảng 1,07 giây xuống 0,93 giây, tương ứng 12,95%. Thời gian đến lúc màn hình đăng nhập báo đã hiển thị xong giảm 22,86%.

Tiếp theo, nhóm so sánh hai bản ứng dụng cùng dùng Baseline Profile, trong đó một bản có thêm Startup Profile. Nhóm thực hiện hai đợt đo và đổi thứ tự chạy ở đợt thứ hai để kiểm tra lại kết quả. Ở đợt thứ hai, trung vị thời gian đến khung hình đầu tiên giảm 7,66%; trung vị thời gian tính đến khi ứng dụng báo đã hiển thị xong màn hình đăng nhập giảm 11,05%. Cả hai đợt đều ghi nhận thời gian giảm, nhưng mức giảm khác nhau.

Như vậy, hai kỹ thuật đã được triển khai và ghi nhận cải thiện trên Food App trong trường hợp đã đo. Báo cáo cũng trình bày các lần thử chưa đạt và việc bộ cài tăng kích thước khi thêm Startup Profile. Kết quả hiện có được đo trên một điện thoại, chưa đủ để khẳng định mọi thiết bị hoặc mọi lần mở ứng dụng đều đạt mức cải thiện tương tự.

Từ khóa: Android; Baseline Profile; Startup Profile; thời gian khởi động; Macrobenchmark.

<!-- page -->
# Mục lục

{{TOC}}

## Cách đọc các bảng và hình

Thời gian trong bảng được ghi bằng mili giây, viết tắt là ms; 1.000 ms bằng một giây. TTID là thời gian từ khi bắt đầu mở ứng dụng đến khung hình đầu tiên. TTFD là thời gian đến lúc ứng dụng báo đã hiển thị xong phần nội dung được chọn để đo. Trong báo cáo này, mốc TTFD được đặt ở màn hình đăng nhập.

D, E và F là ký hiệu các cách chuẩn bị hoặc bản ứng dụng dùng để so sánh. Ý nghĩa cụ thể được nêu ở từng đợt đo. Không lấy E ở đợt cũ ghép với F ở đợt mới để tính mức cải thiện, vì chúng có thể dùng các bộ profile khác nhau.

Trong bảng kết quả, n là số lần đo, TB là trung bình, còn Min–max là giá trị nhỏ nhất và lớn nhất. Trung vị là giá trị ở giữa sau khi xếp thời gian từ thấp đến cao. Với chín lần đo, đó là giá trị thứ năm; với mười lần đo, đó là trung bình của giá trị thứ năm và thứ sáu.

Sơ đồ dùng để giải thích các bước xử lý. Riêng hình về DEX sử dụng kích thước thật, nhưng không thể hiện vị trí chính xác của từng hàm. Biểu đồ thời gian giữ tất cả các lần đo, kể cả những lần chậm. Tài liệu được dẫn bằng số trong ngoặc vuông; số liệu kết quả đều lấy từ Food App.

<!-- page -->
# 1. Đặt vấn đề

## 1.1. Lý do chọn đề tài

Thời gian chờ khi mở ứng dụng ảnh hưởng trực tiếp đến trải nghiệm sử dụng. Với ứng dụng đặt đồ ăn, người dùng phải đi qua màn hình mở đầu trước khi đăng nhập, xem món hoặc đặt hàng. Ngay cả khi chưa tải thực đơn, ứng dụng vẫn cần chuẩn bị chương trình và giao diện. Đây là phần công việc có thể nghiên cứu riêng, không phải chờ đánh giá toàn bộ hệ thống đặt hàng.

Food App được chọn vì có mã nguồn thật và sử dụng Kotlin, Jetpack Compose cùng các thành phần thường gặp trong ứng dụng Android. Mã gốc được công bố tại kho leloi04/food-app [11]. Trên giao diện, ứng dụng có tên “Restaurant Management”. Báo cáo sử dụng chính ứng dụng này và dữ liệu đo của dự án.

Trong đợt đo Baseline trên điện thoại, khi chưa biên dịch trước mã ứng dụng, trung vị thời gian đến khung hình đầu tiên là khoảng 1,07 giây. Thời gian đến lúc màn hình đăng nhập báo đã hiển thị xong là khoảng 1,38 giây. Các con số cho thấy khoảng chờ thực tế trong điều kiện thử nghiệm, nhưng chưa chỉ ra phần nào gây chậm nhất.

Vì vậy, nhóm chọn cách thay đổi từng yếu tố rồi đo lại, thay vì chỉ nhìn giao diện và phỏng đoán nguyên nhân. Hai kỹ thuật được nghiên cứu là Baseline Profiles và Startup Profiles, với cách hoạt động và phép so sánh riêng.

## 1.2. Vấn đề cần giải quyết

Báo cáo cần trả lời hai việc: đã áp dụng đúng kỹ thuật hay chưa, và sau khi áp dụng thì thời gian mở ứng dụng có giảm hay không. Việc tạo được tệp profile chỉ trả lời một phần của câu hỏi thứ nhất; muốn kết luận về tốc độ vẫn phải đo.

Đề tài tập trung vào việc tìm hiểu, triển khai và kiểm chứng các kỹ thuật sẵn có của Android trên Food App. Nhóm không đề xuất một thuật toán biên dịch mới. Các thay đổi khác trong ứng dụng cũng cần được giữ giống nhau khi so sánh, để không quy nhầm tác dụng của chúng cho profile.

<!-- page -->
## 1.3. Mục tiêu nghiên cứu

Mục tiêu đầu tiên là áp dụng Baseline Profile để Android có thể biên dịch trước phần mã được lựa chọn. Mục tiêu tiếp theo là áp dụng Startup Profile để công cụ tạo bộ cài sắp xếp lại mã phục vụ khởi động. Sau đó, nhóm đo thời gian và kiểm tra các tệp đầu ra để đánh giá kết quả.

| Câu hỏi | Cách kiểm tra | Dữ liệu cần xem |
|---|---|---|
| Baseline Profile có giúp mở ứng dụng nhanh hơn không? | Cùng một APK, thay cách chuẩn bị mã trên điện thoại | Log biên dịch và thời gian mở |
| Thêm Startup Profile có giúp ích khi đã dùng Baseline không? | Hai APK giống các thiết lập khác, chỉ một bản thêm Startup | Cấu trúc DEX và hai đợt đo |
| Có hạn chế hoặc đánh đổi nào? | Xem kích thước, các lần đo và các lần thử trước | APK, DEX, độ dao động của kết quả |

## 1.4. Giới hạn phạm vi

Nhóm chỉ đo trường hợp chưa đăng nhập: dừng tiến trình ứng dụng cũ, mở lại ứng dụng và chờ đến màn hình đăng nhập. Cách đo này buộc Android tạo lại tiến trình, thay vì chỉ đưa ứng dụng đang chạy trở lại màn hình. Tiến trình có thể hiểu là phần chương trình đang hoạt động và được hệ điều hành quản lý.

Trong hai bản E/F mới, mã nguồn, Baseline Profile và các thiết lập tối ưu khác được giữ giống nhau. F có thêm Startup Profile. Với phép đo Baseline trước đó, D và E dùng cùng một APK nhưng khác cách Android chuẩn bị mã. Chi tiết từng phép so sánh được trình bày ở Chương 5.

Báo cáo chưa đánh giá tốc độ tải thực đơn, đặt hàng, thanh toán, mức dùng pin hay RAM. Vì thế, thời gian mở màn hình đăng nhập giảm không có nghĩa mọi chức năng đều nhanh hơn. Nhóm kiểm tra thêm thao tác chuyển từ đăng nhập sang đăng ký rồi quay lại, nhưng chưa kiểm thử toàn bộ nghiệp vụ của ứng dụng.

<!-- page -->
# 2. Cơ sở kỹ thuật

## 2.1. Mã nguồn trở thành ứng dụng như thế nào?

Lập trình viên viết chương trình bằng Kotlin hoặc Java. Các công cụ phát triển sau đó chuyển mã nguồn sang những dạng mã trung gian, xử lý thư viện và đóng gói thành APK. APK là tệp dùng để cài ứng dụng lên điện thoại. Bên trong có mã chương trình, hình ảnh, tài nguyên giao diện và những thành phần cần thiết khác.

![Hình 1. Các bước chính từ mã nguồn đến ứng dụng chạy trên điện thoại.](figures/01-build.png)

Trong dự án này, R8 là công cụ tối ưu mã ở bước tạo bộ cài. Mã sau xử lý được lưu theo định dạng DEX. Điện thoại dùng ART, bộ phận thực thi chương trình của Android, để chạy mã DEX [1]. Nói cách khác, khi mở ứng dụng, điện thoại không lấy toàn bộ mã Kotlin rồi chạy lại các bước tạo bộ cài trong Android Studio.

Sự phân biệt này rất quan trọng với đề tài. Startup Profile tác động khi tạo APK, còn Baseline Profile được sử dụng để chuẩn bị mã trên thiết bị. Muốn biết hai kỹ thuật có được áp dụng đúng hay không, nhóm phải kiểm tra cả bộ cài đầu ra lẫn cách Android chuẩn bị mã trước khi đo.

<!-- page -->
## 2.2. Vì sao biên dịch trước có thể giúp mở nhanh hơn?

DEX chứa mã ở dạng trung gian. Để chạy chương trình, Android dùng ART với các cơ chế như thông dịch, biên dịch khi chương trình đang chạy hoặc biên dịch trước [1], [2]. Ở đây, biên dịch là chuyển mã trung gian thành mã máy phù hợp với bộ xử lý của thiết bị.

![Hình 2. Baseline Profile giúp Android lựa chọn phần mã cần biên dịch trước.](figures/02-art.png)

Biên dịch trong lúc chạy thường được gọi là JIT. Biên dịch trước được gọi là AOT. Khi đã có mã AOT phù hợp, Android có thể sử dụng phần mã đó thay vì phải xử lý theo các cách còn lại. Baseline Profile cho biết những phần mã nên được ưu tiên chuẩn bị [3]. Báo cáo dùng các chữ viết tắt này để đối chiếu với công cụ và log của Android.

Thời gian mở ứng dụng còn bao gồm việc khởi tạo tiến trình, đọc dữ liệu và hiển thị giao diện. Biên dịch trước chỉ giúp xử lý một phần trong số đó. Vì vậy, mức cải thiện tốc độ chạy mã không nhất thiết bằng mức giảm tổng thời gian mở ứng dụng.

Trong thử nghiệm, nhóm chủ động chuẩn bị hai trường hợp: chưa AOT cho mã ứng dụng và đã biên dịch theo profile. Đây là cách kiểm tra riêng tác dụng của Baseline, không phải mô tả rằng mọi lần người dùng cài ứng dụng đều diễn ra bằng những lệnh thủ công giống nhóm.

<!-- page -->
## 2.3. Baseline Profile và Startup Profile khác nhau ở đâu?

Profile là tệp mô tả những lớp và hàm cần được ưu tiên xử lý. Baseline Profile được dùng để hướng dẫn Android biên dịch trước mã. Startup Profile được công cụ R8 dùng khi tạo APK, nhằm bố trí mã phục vụ khởi động hợp lý hơn [4]. Hai kỹ thuật cùng hỗ trợ tốc độ mở ứng dụng nhưng tác động ở những bước khác nhau.

| Nội dung | Baseline Profile | Startup Profile |
|---|---|---|
| Được dùng ở đâu? | ART trên điện thoại | R8 khi tạo APK |
| Dùng để làm gì? | Chọn phần mã để biên dịch trước | Sắp xếp mã DEX phục vụ khởi động |
| Kiểm tra đã áp dụng bằng cách nào? | Xem profile trong APK, log cài và trạng thái biên dịch | Xem thông tin R8 và DEX trong APK |
| Đo trong đề tài như thế nào? | Cùng APK, thay cách chuẩn bị mã | Hai APK, cùng Baseline, một bản thêm Startup |

Theo hướng dẫn Android, Startup Profile nên tập trung vào phần mã cần cho lần hiển thị đầu tiên. Baseline có thể bao quát thêm các thao tác quan trọng khác [4]. Trong Food App, nhóm vì vậy thu lại Startup gần thời điểm xuất hiện khung hình đầu tiên, còn Baseline giữ phạm vi rộng hơn của quá trình vào màn hình đăng nhập.

Những mức cải thiện được nêu trong tài liệu Android giúp giải thích tiềm năng của kỹ thuật, nhưng không thay thế kết quả đo của Food App. Một profile được áp dụng đúng vẫn có thể không làm tổng thời gian giảm rõ rệt. Báo cáo kiểm tra điều này bằng các lần đo thực tế, đồng thời giữ lại những lần thử chưa có tác dụng.

<!-- page -->
## 2.4. Đo từ lúc nào đến lúc nào?

Thời gian mở ứng dụng sẽ khác nhau tùy ứng dụng đã chạy sẵn hay chưa. Nếu chương trình còn trong bộ nhớ, việc quay lại màn hình có thể nhanh hơn nhiều so với tạo lại tiến trình. Vì vậy, mọi lần đo chính trong báo cáo đều bắt đầu sau khi tiến trình ứng dụng cũ đã được dừng. Tài liệu Android gọi trường hợp này là cold start.

TTID là thời gian đến khung hình đầu tiên. Khung hình đó chưa nhất thiết là màn hình đăng nhập đã hoàn tất. TTFD tính đến thời điểm ứng dụng báo đã hiển thị xong nội dung cần đo [7]. Trong Food App, nhóm đặt lệnh `ReportDrawn()` ở LoginScreen, tức màn hình đăng nhập. Vì vậy, TTFD không bao gồm công việc xảy ra sau khi người dùng đăng nhập.

| Chỉ số | Dùng để xem điều gì? | Cần lưu ý |
|---|---|---|
| TTID | Bao lâu thì có khung hình đầu tiên? | Có thể chưa hoàn tất giao diện đăng nhập |
| TTFD | Bao lâu thì đến lệnh báo của Login? | Phụ thuộc vị trí đặt ReportDrawn |
| Kích thước APK/DEX | Bộ cài và cách tổ chức mã thay đổi ra sao? | Tệp nhỏ hơn chưa đủ chứng minh mở nhanh hơn |
| Kiểm tra Login | Lần đo có vào đúng màn hình không? | Không kiểm tra mọi chức năng của ứng dụng |

Nhóm dùng thư viện Macrobenchmark và chỉ số `StartupTimingMetric` để lấy kết quả chính [8]. Mỗi lần chạy có dữ liệu và bản ghi hoạt động để kiểm tra lại. Thông báo cài đặt thành công của Android Studio chỉ cho biết quá trình cài APK đã xong; thời gian trong thông báo đó không được dùng làm thời gian khởi động.

<!-- page -->
# 3. Food App trước khi áp dụng profile

## 3.1. Những việc diễn ra khi mở ứng dụng

Food App sử dụng Kotlin và Jetpack Compose để xây dựng giao diện. Khi mở ứng dụng, Android tạo tiến trình và khởi tạo những thành phần liên quan. MainActivity, thành phần quản lý màn hình chính của chương trình, thiết lập giao diện. AppNavigation sau đó quyết định chuyển người dùng đến màn hình nào.

![Hình 3. Các bước Food App thực hiện trước khi vào màn hình đăng nhập; nhánh đã có token không được đo.](figures/03-app.png)

AuthViewModel đọc token, tức thông tin dùng để duy trì trạng thái đăng nhập, từ nơi lưu trữ DataStore. Nếu không có token, ứng dụng chuyển đến LoginScreen. Nếu có token, chương trình đi theo nhánh kiểm tra tài khoản và vào màn hình chính. Báo cáo chỉ đo nhánh thứ nhất.

Sơ đồ được đối chiếu với MainActivity.kt, phần điều hướng và LoginScreen.kt trong mã nguồn. Như vậy, phép đo bao gồm các bước khởi tạo và chuyển màn hình thật của Food App, chứ không mở một giao diện đăng nhập được tách riêng để thử.

Ứng dụng đo có tên package riêng là `com.example.jetpackcompose.benchmark`. Package là mã nhận diện ứng dụng đối với Android. Bản gốc dùng `com.example.jetpackcompose`; việc thêm hậu tố benchmark giúp tách dữ liệu thử nghiệm khỏi bản gốc. Trường hợp chưa đăng nhập cũng giúp tránh phụ thuộc phản hồi máy chủ trong phép đo hiện tại.

<!-- page -->
## 3.2. Ứng dụng đang chậm ở mức nào?

Trong đợt đo Baseline, khi mã ứng dụng chưa được biên dịch trước, trung vị TTID là 1.068,375 ms và TTFD là 1.380,999 ms. Tức là ứng dụng mất khoảng 1,07 giây để hiển thị khung hình đầu tiên và khoảng 1,38 giây tính đến khi báo đã hiển thị xong màn hình đăng nhập. Các con số này chỉ phản ánh điều kiện đo trên điện thoại được sử dụng trong nghiên cứu.

Trong quá trình phát triển, dự án còn có những thay đổi khác. Một số đối tượng như ApiService, Gson và CredentialManager được chuyển sang chỉ tạo khi cần dùng; cách này gọi là lazy initialization. R8 và resource shrinking cũng được bật để xử lý mã và loại bớt tài nguyên không dùng. Chúng không phải hai kỹ thuật profile đang được đánh giá.

| Yếu tố | Cách xử lý để so sánh đúng |
|---|---|
| Chỉ tạo đối tượng khi cần | Giữ thiết lập giống nhau giữa các bản so sánh |
| R8 và loại bỏ tài nguyên không dùng | Giữ bật ở cả E và F |
| Baseline Profile | Dùng cùng bộ trong E/F mới |
| Startup Profile | Chỉ thêm vào F của cặp mới |
| Biên dịch trên điện thoại | D chưa AOT; E/F được cài profile và biên dịch theo profile |

Trước đây, dự án từng so sánh hai bản trên máy ảo và thay nhiều kỹ thuật cùng lúc. Những số giảm 14,00% TTID, 25,92% TTFD và 82,94% kích thước APK thuộc lần so sánh tổng hợp đó. Báo cáo không lấy chúng để kết luận riêng về Baseline hoặc Startup.

Để đánh giá đúng đề tài, nhóm cần hỏi cụ thể hơn: khi những yếu tố khác được giữ giống nhau, thêm profile có giúp giảm thời gian hay không? Các phần sau trình bày cách triển khai và đo theo câu hỏi này.

<!-- page -->
# 4. Áp dụng kỹ thuật vào Food App

## 4.1. Áp dụng Baseline Profile

Nhóm cho ứng dụng chạy các bước cần thu, lấy thông tin mà Android ghi nhận rồi xử lý thành tệp Baseline. Tệp được đặt tại `app/src/main/profiles/baseline/baseline-prof.txt`. Mỗi quy tắc trong tệp mô tả một lớp hoặc hàm cùng thông tin liên quan. Đó là dữ liệu để công cụ biết phần mã nào cần được ưu tiên.

![Hình 4. Từ quá trình chạy ứng dụng đến việc Android biên dịch theo Baseline Profile.](figures/04-baseline.png)

Khi tạo APK, công cụ chuyển profile sang dạng đóng gói phù hợp. Trên điện thoại, ProfileInstaller 1.4.1 hỗ trợ cài profile. Trước phép đo E/F, nhóm kiểm tra cài thành công rồi yêu cầu Android biên dịch theo profile. Vì vậy, việc đánh giá không chỉ dựa vào tệp văn bản trong mã nguồn.

Bộ Baseline hiện tại có 18.047 quy tắc riêng biệt, được hợp nhất từ quá trình vào Login và phần thu gần khung hình đầu tiên. Quy tắc có thể thuộc mã Food App hoặc thư viện mà ứng dụng sử dụng. Số quy tắc không phải số chức năng được tối ưu.

Android công bố định dạng để mô tả các quy tắc này [10]. Nhóm lấy chúng từ việc chạy thật, không thêm hàm chưa quan sát hoặc tự gắn thông tin giả. Hai bản E/F mới dùng đúng cùng bộ Baseline. Riêng phép đo D/E trước đó sử dụng bộ 17.977 quy tắc, nên kết quả của nó được trình bày riêng.

<!-- page -->
## 4.2. Thu Startup Profile sát lúc hiện khung hình đầu tiên

Những lần thử đầu đã có Startup Profile trong quá trình tạo APK nhưng thời gian mở chưa giảm. Nhóm kiểm tra lại cách thu. Ở cách cũ, chương trình chờ năm giây và kiểm tra giao diện đăng nhập rồi mới yêu cầu lưu. Khoảng chờ này có thể đưa thêm phần mã chạy muộn vào tập dùng cho Startup.

![Hình 5. Cách thu mới: yêu cầu lưu sau khi có thông báo hiển thị ban đầu, rồi kiểm tra tính ổn định qua nhiều lần chạy.](figures/05-capture.png)

Ở cách mới, nhóm gửi yêu cầu lưu ngay sau khi lệnh `am start -S -W` báo đã hiển thị ban đầu. Android cần thêm thời gian để hoàn tất việc lưu, nên quy trình vẫn đợi khoảng một giây. Vì vậy, không nên hiểu đây là cách cắt dữ liệu chính xác đến từng mili giây; mục đích là thu sát giai đoạn mở ứng dụng hơn cách chờ cũ.

Nhóm lặp lại quá trình thu và so sánh các tập quy tắc. Sau 11 lần, ba tập cuối giống nhau. Startup mới có 17.249 dòng, ít hơn bộ rộng trước đó 788 dòng. Việc thu ổn định giúp kiểm tra khả năng lặp lại, nhưng chưa cho biết profile có giúp mở nhanh hơn.

Để trả lời về tốc độ, nhóm tiếp tục tạo hai APK để so sánh. Giữa bộ cũ và mới còn có thay đổi trong tập quy tắc và bộ Baseline hợp nhất. Vì thế, báo cáo không khẳng định chỉ riêng việc bỏ thời gian chờ năm giây đã tạo ra toàn bộ mức cải thiện sau này.

<!-- page -->
## 4.3. Áp dụng Startup Profile và kiểm tra bộ cài

Tệp Startup được đặt tại `app/src/main/profiles/startup/startup-prof.txt`. Trong Gradle, công cụ quản lý việc tạo APK của dự án, nhóm thêm tùy chọn `startupProfile`. E tắt tùy chọn này, F bật; các tùy chọn còn lại và bộ Baseline được giữ giống nhau. R8 dùng Startup Profile khi bố trí mã trong các tệp DEX [5].

![Hình 6. Các tệp DEX trong hai bản E/F; số byte lấy từ APK thực tế.](figures/06-dex.png)

R8 9.2.14 ghi nhận rằng tối ưu bố trí DEX theo profile đã được bật. Trong F, DEX đầu tiên được đánh dấu là DEX phục vụ khởi động và có chứa MainActivity. Tệp DEX thứ hai không mang dấu này. Nhóm cũng so mã băm SHA-256 để xác nhận DEX kiểm tra đúng là DEX trong APK. Mã băm có thể xem như dấu nhận diện để kiểm tra hai tệp có cùng nội dung hay không.

Cách kiểm tra này dựa trên hướng dẫn của Android [6]. Nó xác nhận Startup Profile đã được sử dụng khi tạo APK, thay vì chỉ nằm trong thư mục mã nguồn. Bản F đồng thời vẫn chứa Baseline ở dạng đóng gói, với kích thước 11.484 byte.

Như vậy, nhóm đã có bằng chứng áp dụng cả hai kỹ thuật. Cấu trúc APK thay đổi chưa đủ để kết luận thời gian giảm; phần kết quả ở Chương 6 sẽ trả lời bằng số đo. Việc tách hai bước kiểm tra giúp tránh nhầm giữa “đã bật kỹ thuật” và “đã đo thấy hiệu quả”.

<!-- page -->
# 5. Cách tổ chức và thực hiện phép đo

## 5.1. Thiết bị và công cụ

Nhóm đo trên điện thoại Redmi 23124RN87C chạy Android 13/API 33, dùng bộ xử lý ARM64. Máy tính kết nối với điện thoại qua ADB để cài ứng dụng và chạy bài đo. Kết quả trong báo cáo là thời gian trên điện thoại; không phải thời gian máy tính tạo APK.

| Thành phần | Thiết lập sử dụng |
|---|---|
| Điện thoại | Redmi 23124RN87C, Android 13, ARM64 |
| Công cụ tạo APK | AGP 9.2.1; Gradle 9.5.0; Kotlin 2.2.10 |
| Android SDK | minSdk 24; compileSdk/targetSdk 37 |
| Công cụ đo | Macrobenchmark 1.4.1; StartupTimingMetric |
| Công cụ cài profile | ProfileInstaller 1.4.1 |
| Bản ứng dụng đo | Benchmark, tắt debug, cho phép ghi dữ liệu hiệu năng |
| Trường hợp đo | Dừng tiến trình cũ, mở lại khi chưa đăng nhập |

## 5.2. Các trường hợp được so sánh

| Phép đo | Giữ giống nhau | Yếu tố thay đổi | Số lần mỗi trường hợp |
|---|---|---|---:|
| Baseline D/E, đợt trước | Cùng một APK | Chưa AOT / biên dịch theo profile | 9 |
| Startup E/F, đợt đầu | Mã ứng dụng, Baseline và tối ưu khác | Không có / có thêm Startup | 10 |
| Startup E/F, đợt đo lại | Đúng cặp APK ở đợt đầu | Đổi thứ tự chạy để kiểm tra lại | 10 |

Đợt đo Baseline là một phần của lần thử D/E/F gồm 27 lượt; mỗi nhóm có ba lần mở. Mỗi đợt Startup mới được chia thành bốn nhóm, mỗi nhóm có năm lần mở. Đợt đầu chạy E–F–F–E; đợt sau chạy F–E–E–F. Đổi thứ tự giúp kiểm tra xem kết quả có phụ thuộc vào việc bản nào được chạy trước hay không. Cách sắp xếp này vẫn chưa loại bỏ hết ảnh hưởng của hệ thống.

<!-- page -->
## 5.3. Chuẩn bị trước mỗi nhóm đo

Ở điện thoại dùng cho thử nghiệm, bước tự cài lại APK để chuẩn bị biên dịch của Macrobenchmark gặp hạn chế. Nhóm chuyển sang dùng script, tức chương trình tự động chạy các bước chuẩn bị trên máy tính, rồi tắt bước chuẩn bị tương ứng trong Macrobenchmark. Android hỗ trợ cách này qua tham số `androidx.benchmark.compilation.enabled=false` [9]. Công cụ vẫn thực hiện đo và lưu kết quả.

![Hình 7. Các bước chuẩn bị, chạy và lưu dữ liệu của mỗi nhóm đo.](figures/07-protocol.png)

Đầu mỗi nhóm, script cài mới bản benchmark và kiểm soát việc tự cài profile. Trường hợp D giữ ở chế độ `verify`, tức chưa AOT cho mã ứng dụng trong phép so sánh này. E/F được cài profile rồi chạy lệnh biên dịch `speed-profile`. Script kiểm tra chế độ biên dịch thực tế và lưu log trước khi bắt đầu đo.

Sau đó, Macrobenchmark lần lượt dừng tiến trình cũ, mở ứng dụng và kiểm tra đã đến đúng màn hình đăng nhập. Việc kiểm tra giúp phát hiện trường hợp ứng dụng mở sai hoặc lỗi nhưng lại có thời gian ngắn. Nhóm không chỉ dựa vào tên hàm test để kết luận profile đã được cài đúng.

Hai đợt Startup mới dùng các APK đã chuẩn bị sẵn, không tạo lại APK giữa các nhóm. Người dùng xác nhận để điện thoại tự chạy. Nhóm lưu thêm thông tin pin, nhiệt và hệ điều hành để mô tả điều kiện. Điện thoại vẫn có thể chạy công việc nền của hệ thống, nên không xem đây là môi trường hoàn toàn không có nhiễu.

<!-- page -->
## 5.4. Tổng hợp thời gian đo

Nhóm xuất từng lần đo ra CSV, một dạng tệp bảng dữ liệu. Tất cả các lần chạy đều được giữ lại, gồm lần đầu và những lần chậm. Báo cáo dùng trung vị làm số đại diện chính. So với trung bình, trung vị ít bị kéo lên bởi một vài lần có thời gian rất cao. Bảng vẫn có trung bình, giá trị nhỏ nhất và lớn nhất để người đọc thấy mức dao động.

Cách tính mức giảm là lấy thời gian trước trừ thời gian sau, chia cho thời gian trước rồi nhân 100%:

Mức giảm (%) = (trung vị trước − trung vị sau) / trung vị trước × 100.

Với Baseline, nhóm lấy D làm mốc và so với E trong cùng đợt. Với Startup, nhóm lấy E làm mốc và so với F trong từng đợt mới. Nếu kết quả dương, thời gian sau thấp hơn. Không cộng hai tỷ lệ giảm hoặc lấy số ở những đợt khác nhau ghép thành một phép so sánh mới.

## 5.5. Kiểm tra dữ liệu trước khi kết luận

Script kiểm tra đối chiếu số lần đo, các giá trị thời gian, trung vị và tệp kết quả gốc. Script còn xem mã nhận diện APK, log chuẩn bị biên dịch, thông tin thiết bị và các bản ghi Perfetto. Perfetto là công cụ ghi hoạt động hệ thống, giúp xem lại điều gì đã xảy ra trong lúc chạy. Hai đợt Startup mới cũng được kiểm tra là dùng đúng cùng cặp APK và cùng mã bài đo.

Kết quả PASS cho biết những nội dung được kiểm tra đã khớp. Nó không có nghĩa mọi tác vụ nền đều đã bị loại bỏ, hoặc kết quả đã được chứng minh bằng một phép kiểm định thống kê. Báo cáo chỉ kết luận những gì dữ liệu hiện có cho thấy: thời gian trung vị giảm ở cả hai đợt Startup, nhưng mức giảm không giống nhau.

<!-- page -->
# 6. Kết quả đo trên điện thoại

## 6.1. Kết quả khi áp dụng Baseline Profile

Nhóm cài cùng một APK và đo hai cách chuẩn bị. Với D, mã ứng dụng chưa được AOT. Với E, Android đã cài profile và biên dịch theo profile. Mỗi cách có chín lần đo. Trong đợt D/E/F này, thứ tự chạy là D1–E1–F1–F2–D2–E2–E3–F3–D3; mỗi nhóm có ba lần mở. Phần dưới chỉ so sánh D và E để xem tác dụng của Baseline.

{{TABLE:baseline}}

![Hình 8. Thời gian từng lần đo Baseline; mỗi chấm là một lần mở, vạch ngang là trung vị.](figures/08-baseline.png)

Trung vị TTID giảm 138,343 ms, tương ứng 12,95%; trung vị TTFD giảm 315,702 ms, tương ứng 22,86%. Kết quả cho thấy ứng dụng mở nhanh hơn sau khi được biên dịch theo Baseline Profile, khi so sánh bằng trung vị của từng nhóm đo.

Biểu đồ cũng cho thấy các lần chạy dao động khá rộng. Không phải mọi lần E đều nhanh hơn mọi lần D. Bộ Baseline ở đây có 17.977 quy tắc, khác bộ hiện tại; vì vậy không lấy E trong bảng này để làm mốc cho phép đo Startup mới.

<!-- page -->
## 6.2. Kết quả Startup Profile ở đợt đo đầu

Nhóm tạo hai bản mới: E dùng Baseline; F dùng cùng Baseline và có thêm Startup Profile. Những thiết lập khác được giữ giống nhau. Cả hai bản đều được cài profile và biên dịch theo profile trên điện thoại trước khi đo. Mỗi bản có mười lần mở, chia thành hai nhóm năm lần, theo thứ tự E1–F1–F2–E2.

{{TABLE:exploratory}}

![Hình 9. Các lần đo Startup ở đợt đầu; giữ cả những lần mở mất nhiều thời gian.](figures/08-exploratory.png)

Trung vị TTID của E là 895,963 ms, còn F là 712,409 ms, giảm 20,49%. Trung vị TTFD giảm từ 1.014,992 xuống 827,044 ms, tương ứng 18,52%. Như vậy, ở đợt đầu, bản có thêm Startup Profile có thời gian thấp hơn ở cả hai chỉ số.

Tuy nhiên, một số lần chạy chậm hơn nhiều so với phần còn lại. Chẳng hạn, TTID cao nhất của E là khoảng 2.796,395 ms. Giá trị này vẫn được giữ trong bảng và biểu đồ. Trung bình vì vậy cao hơn trung vị.

Nhóm chưa chốt mức giảm chỉ từ đợt đầu, mà tiếp tục đo lại bằng đúng hai APK đó và đổi thứ tự chạy. Việc đo lại giúp kiểm tra liệu kết quả theo hướng nhanh hơn có xuất hiện thêm lần nữa hay không. Hai đợt được báo cáo riêng, không gộp thành một tỷ lệ chung.

<!-- page -->
## 6.3. Kết quả khi đo lại Startup Profile

Đợt đo lại giữ nguyên cặp APK, chương trình chạy bài đo và mã kiểm tra của đợt đầu. Trước khi đo, nhóm đổi thứ tự thành F1–E1–E2–F2. Mỗi nhóm vẫn có năm lần mở, tổng cộng 20 lần mới. Người dùng xác nhận để điện thoại tự chạy trong thời gian này.

{{TABLE:confirmation}}

![Hình 10. Kết quả đo lại: bản thêm Startup vẫn có trung vị thấp hơn, nhưng chênh lệch nhỏ hơn đợt đầu.](figures/08-confirmation.png)

TTID giảm từ 909,420 xuống 839,737 ms, tức bớt 69,684 ms, tương ứng 7,66%. TTFD giảm 117,575 ms, tương ứng 11,05%. Báo cáo chọn các tỷ lệ này làm kết quả chính khi trình bày ngắn gọn về Startup, đồng thời vẫn công bố đợt đầu để đối chiếu.

Điều đáng chú ý là cả hai đợt đều có trung vị giảm, nhưng mức giảm khác nhau. TTID của E ở đợt đo lại nằm trong khoảng 845,003–1.393,451 ms; F trong khoảng 695,903–1.468,806 ms. F vẫn có lần chậm hơn giá trị cao nhất của E. Vì thế, kết quả cho thấy trung vị giảm trong hai đợt đã đo, không bảo đảm mọi lần mở đều nhanh hơn.

<!-- page -->
## 6.4. Bộ cài thay đổi như thế nào?

Ngoài thời gian, nhóm kiểm tra kích thước và các tệp DEX để xem Startup Profile đã tác động vào APK ra sao. Bảng 10 ghi bằng byte để tránh nhầm giữa các cách quy đổi MB và MiB. Kích thước DEX là kích thước tệp sau khi lấy ra khỏi APK, khác với phần dung lượng đã được nén trong bộ cài.

| Nội dung | E: Baseline | F: Baseline + Startup |
|---|---:|---:|
| Kích thước APK (byte) | 2.746.797 | 2.845.159 |
| Số tệp DEX | 1 | 2 |
| classes.dex (byte) | 3.815.796 | 1.584.720 |
| classes2.dex (byte) | Không có | 2.458.108 |
| DEX đầu được đánh dấu phục vụ khởi động | Không | Có |
| MainActivity có trong DEX đầu | Có | Có |

Bản F lớn hơn E 98.362 byte, khoảng 3,58%. Tổng kích thước DEX sau giải nén của F cũng tăng. Như vậy, Startup trong thử nghiệm này giúp tổ chức lại mã phục vụ việc mở ứng dụng, nhưng không làm bộ cài nhỏ hơn.

DEX đầu của F nhỏ hơn là dấu hiệu thay đổi cấu trúc, không tự chứng minh rằng đó là nguyên nhân duy nhất làm thời gian giảm. Nhóm dùng kiểm tra APK để xác nhận đã áp dụng kỹ thuật, còn dùng phép đo E/F để đánh giá tốc độ. Cần xem cả hai loại kết quả.

Sau khi đo, nhóm kiểm tra bản F bằng thao tác mở màn hình đăng nhập, chuyển sang đăng ký rồi quay lại. Kết quả đạt cho các bước này; profile cũng được cài thành công. APK dùng để demo được lưu riêng để tránh chọn nhầm bản debug chưa được đo.

<!-- page -->
# 7. Thảo luận kết quả

## 7.1. Vì sao những lần thử đầu chưa nhanh hơn?

Những lần thử trước đã có Startup Profile khi tạo APK nhưng thời gian không giảm. Điều đó cho thấy cần tách hai câu hỏi: công cụ đã áp dụng profile hay chưa, và profile ấy có ích cho ứng dụng cụ thể hay không. Câu hỏi thứ hai phải được trả lời bằng phép đo.

| Bộ Startup đã thử trước đây | TTID so với bản chỉ dùng Baseline | TTFD so với bản chỉ dùng Baseline |
|---|---:|---:|
| Thu từ máy ảo API 37 | Tăng 23,06% | Tăng 11,46% |
| Thử lọc theo cờ S trong profile | Tăng 9,67% | Tăng 10,12% |
| Thu trên API 33 và chờ Login ổn định | Tăng 11,90% | Tăng 10,76% |

Trong bảng, cờ S là ký hiệu đánh dấu phần mã liên quan đến khởi động. Nhóm đã thử lọc theo ký hiệu này, kiểm tra khác biệt giữa các phiên bản Android và thu lại gần lúc có khung hình đầu tiên. Cặp E/F dùng bộ mới có thời gian giảm ở hai đợt. Tuy nhiên, các bộ còn khác nhau về quy tắc, thông tin đánh dấu và Baseline hợp nhất. Chưa đủ dữ liệu để xác định một nguyên nhân duy nhất làm kết quả thay đổi.

Có một đợt gồm 27 lần được đánh dấu bị nhiễu sau khi người dùng xác nhận đã sử dụng điện thoại trong lúc đo. Dữ liệu vẫn được lưu nhưng không dùng để kết luận hiệu quả. Toàn bộ lịch sử có 141 lần ở sáu đợt đầy đủ, gồm cả đợt bị nhiễu; 21 lần của một đợt tạm dừng được giữ riêng. Hai đợt Startup mới chỉ có tổng cộng 40 lần mở.

Giữ các kết quả chưa đạt giúp người đọc thấy rõ quá trình thử và giới hạn của kỹ thuật. Kết quả cuối hỗ trợ cách triển khai hiện tại, chứ không cho phép kết luận profile nào cũng có ích hoặc càng nhiều quy tắc thì càng nhanh.

<!-- page -->
## 7.2. Những điều kết quả hiện tại chưa trả lời được

Điện thoại vẫn phải xử lý công việc của hệ điều hành trong khi đo. Việc người dùng không thao tác giúp giảm một nguồn nhiễu, nhưng không loại bỏ mọi hoạt động nền. Nhiệt độ, lịch phân chia CPU và dữ liệu còn trong bộ đệm đều có thể làm thời gian thay đổi. Đổi thứ tự E/F là một bước kiểm tra thêm, chưa thể kiểm soát hết những yếu tố này.

Hai chỉ số cũng chỉ phản ánh các mốc đã chọn. TTID dừng ở khung hình đầu tiên. TTFD dừng ở lệnh `ReportDrawn()` của Login; vị trí này được giữ giống nhau giữa hai bản. Chúng không cho biết mất bao lâu để tải món hoặc hoàn thành một đơn hàng. Khi xem bản ghi Perfetto, cũng không được cộng các khoảng xử lý lồng nhau rồi coi đó là tổng thời gian mở ứng dụng.

Mỗi đợt Startup chỉ có mười lần cho mỗi bản và được chạy theo từng nhóm. Dữ liệu có thể chịu ảnh hưởng chung trong cùng nhóm. Vì chưa thực hiện phân tích thống kê phù hợp, báo cáo không khẳng định kết quả đã đạt ý nghĩa thống kê. Điều có thể nói là trung vị giảm ở hai đợt, với mức giảm TTID lần lượt là 20,49% và 7,66%.

Ngoài ra, kết quả chính mới có trên một điện thoại Android 13. Bộ Baseline dùng cho D/E trước đó cũng khác bộ trong hai đợt Startup mới. Muốn đánh giá riêng Baseline hiện tại, cần có thêm phép D/E cho đúng bộ này. Muốn mở rộng kết luận, cần đo thêm thiết bị và những trường hợp sử dụng khác.

Bảng dữ liệu và mã thực hiện phép đo được lưu trong repo. APK và các bản ghi lớn được lưu riêng trên máy tính, chưa đưa toàn bộ lên GitHub. Người tải repo có thể tạo lại bảng và biểu đồ từ CSV/JSON. Để kiểm tra đầy đủ dữ liệu gốc, cần có thêm các tệp đã lưu riêng.

<!-- page -->
# 8. Kết luận và hướng phát triển

## 8.1. Kết luận

Nhóm đã áp dụng cả Baseline Profile và Startup Profile vào Food App. Baseline được đưa vào APK, cài trên điện thoại và dùng để biên dịch trước mã. Startup được R8 sử dụng khi sắp xếp DEX. Nhóm kiểm tra các bước này rồi mới dùng số đo để đánh giá hiệu quả.

| Nội dung | Kết quả chính | Được đo trong trường hợp nào? |
|---|---|---|
| Baseline, đợt D/E trước | TTID giảm 12,95%; TTFD giảm 22,86% | Cùng APK, chín lần cho mỗi cách chuẩn bị |
| Startup, đợt đo lại | TTID giảm 7,66%; TTFD giảm 11,05% | Cặp E/F mới, mười lần cho mỗi bản |
| Đo lặp lại Startup | Trung vị đều giảm ở cả hai đợt mới | Cùng điện thoại; không gộp tỷ lệ |
| Kích thước bộ cài | APK tăng 98.362 byte | Bản F so với E của cặp mới |

Với phạm vi mở ứng dụng khi chưa đăng nhập, đề tài đã có kết quả triển khai và số liệu cho thấy cải thiện. Baseline và Startup được đánh giá bằng những phép so sánh riêng; không lấy tác dụng của việc trì hoãn tạo đối tượng hay loại bỏ tài nguyên để chứng minh thay cho chúng. Kết quả chưa phải cam kết về tốc độ trên mọi điện thoại.

## 8.2. Hướng phát triển

Bước tiếp theo nên là đo cùng các bản ứng dụng trên nhiều điện thoại và phiên bản Android, với kế hoạch so sánh được xác định trước. Cần bổ sung phép D/E cho bộ Baseline hiện tại để có số liệu riêng của bộ này. Sau đó có thể đo trường hợp đã đăng nhập, nhưng phải chuẩn bị dữ liệu và điều kiện mạng ổn định.

Với Startup, nhóm có thể thử các thời điểm kết thúc thu khác nhau trong khi giữ nguyên Baseline. Cách này giúp tìm hiểu rõ hơn ảnh hưởng của phạm vi thu. Mỗi lần thay đổi vẫn cần kiểm tra chức năng, lưu tất cả kết quả và so sánh với bản phù hợp, thay vì chỉ giữ lần có số giảm đẹp nhất.

<!-- page -->
# Tài liệu tham khảo

[1] Android Open Source Project. “Android runtime and Dalvik”. https://source.android.com/docs/core/runtime

[2] Android Open Source Project. “Implement ART just-in-time compiler”. https://source.android.com/docs/core/runtime/jit-compiler

[3] Android Developers. “Baseline Profiles overview”. https://developer.android.com/topic/performance/baselineprofiles/overview

[4] Android Developers. “Difference between Baseline Profiles and Startup Profiles”. https://developer.android.com/topic/performance/baselineprofiles/difference-baseline-startup

[5] Android Developers. “Create Startup Profiles”. https://developer.android.com/topic/performance/startupprofiles/dex-layout-optimizations

[6] Android Developers. “Confirm Startup Profiles optimization”. https://developer.android.com/topic/performance/baselineprofiles/confirm-startup-profiles

[7] Android Developers. “App startup time”. https://developer.android.com/topic/performance/issues/launch-time

[8] Android Developers. “Write a Macrobenchmark”. https://developer.android.com/topic/performance/benchmarking/macrobenchmark-overview

[9] Android Developers. “Macrobenchmark instrumentation arguments”. Phần androidx.benchmark.compilation.enabled. https://developer.android.com/topic/performance/benchmarking/macrobenchmark-instrumentation-args

[10] Android Developers. “Manually create and measure Baseline Profiles”. https://developer.android.com/topic/performance/baselineprofiles/manually-create-measure

[11] leloi04. “food-app”, kho mã nguồn gốc. https://github.com/leloi04/food-app

[12] mingrammer. “Diagrams: Diagram as Code”. https://github.com/mingrammer/diagrams

Nhóm đối chiếu các tài liệu trực tuyến ngày 08/11/2026. Đây là tài liệu kỹ thuật và kho mã nguồn; báo cáo không gán DOI hoặc thông tin xuất bản của bài báo khoa học cho các nguồn này.

<!-- page -->
# Phụ lục A. Tìm dữ liệu và dựng lại tài liệu

## A.1. Dữ liệu được lưu ở đâu?

Các đường dẫn dưới đây tính từ thư mục gốc của repo. Dữ liệu Baseline nằm tại `docs/measurements/2026-11-07/physical-profiles/phone-captured-idle/`. Hai đợt Startup nằm trong `initial-display/exploratory/` và `initial-display/confirmation/` dưới cùng thư mục physical-profiles. Mỗi đợt có bảng từng lần đo, bảng tổng hợp, mô tả cách đo và kết quả kiểm tra.

Kết quả kiểm tra DEX nằm trong `initial-display/startup-verification.json`. Tệp `initial-display/cross-study-check.json` ghi việc kiểm tra hai đợt có dùng cùng APK và bài đo hay không. Quá trình thử và điều chỉnh được lưu tại `docs/profile-refinement-notes.md`; kết quả tổng hợp nằm tại `docs/physical-profile-results.md`.

## A.2. Cách nhận diện đúng cặp APK

SHA-256 của E:

`b2664db3008b69ef71042e20340a12f1b67f72a8b992d10708badcbd21359ccf`

SHA-256 của F:

`b92c7c1768e02a2485e429869be89fa649b09034f183d0e332d4c76ca9763a67`

APK demo được lưu tại `build/artifacts/food-app-initial-display-startup-profile.apk`. Bộ bằng chứng cục bộ là `build/artifacts/physical-profile-evidence.zip`. Hai tệp build này không nằm trong Git.

## A.3. Dựng lại bảng, hình và báo cáo

Sơ đồ dùng thư viện mingrammer/diagrams [12]. Biểu đồ dùng Matplotlib để đọc từng lần đo trong CSV và kiểm tra trung vị với JSON. Mã tạo hình và Word nằm trong `docs/paper/build_figures.py` và `docs/paper/build_report.py`. Chạy lại các công cụ này chỉ tạo tài liệu, không đo lại điện thoại.

Bản Word có thể sửa; bản PDF dùng để đọc và kiểm tra bố cục. Trước khi nộp, nhóm cần điền thông tin bìa, kiểm tra nội dung, giải thích được phương pháp và thực hiện đúng yêu cầu sử dụng AI của học phần.
