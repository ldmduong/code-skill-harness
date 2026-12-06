# Hướng dẫn sử dụng Code Skill Harness v1.2

## Harness hữu ích khi nào?

Giá trị rõ nhất của harness là giúp phiên sau tiếp tục đúng việc và cho phép kiểm tra một bản sửa cụ thể bằng Reviewer độc lập. Nếu công việc chỉ là sửa một lỗi nhỏ đã có test tái hiện, chạy trực tiếp thường là lựa chọn hợp lý.

| Tình huống | Chọn | Ví dụ |
|---|---|---|
| Biết module cần sửa, hoàn thành trong phiên, không cần lịch sử | Direct | Sửa hàm xử lý danh sách rỗng và thêm một test |
| Cần quy ước riêng của repo hoặc để gate đánh giá phạm vi | Lite | Sửa đặt hàng và tra lại quy tắc thứ tự khóa SKU |
| Phải ngắt phiên, ngày mai tiếp tục | Lite có theo dõi | Lưu test còn đỏ và một bước tiếp theo vào handoff |
| Thay đổi nhạy cảm, nhiều module hoặc cần bằng chứng nghiệm thu | Full | Đổi transaction, schema, phân quyền hoặc luồng thanh toán |
| Chỉ muốn hiểu luồng code | Gọi read-code | Nhờ agent lần từ endpoint đến nơi ghi dữ liệu |

Direct là cách làm việc bên ngoài quy trình harness. Khi so sánh benchmark, dùng checkout riêng chưa cài harness cho Direct. Lite và Full là hai profile của harness.

## Cài vào dự án

Cần Git và Python 3.10 trở lên. Ví dụ trên PowerShell, với dự án có sẵn ở D:\pixelgame:

~~~powershell
git clone --branch v1.2 https://github.com/ldmduong/code-skill-harness.git D:\code-skill-harness
python D:\code-skill-harness\scripts\install.py D:\pixelgame
cd D:\pixelgame
python .skill-harness/scripts/harness_cli.py --help
~~~

Mặc định là Lite. Để chọn Full làm mặc định ngay lần cài đầu, thêm `--profile full` vào lệnh cài. Nếu muốn kiểm tra hồ sơ trước khi commit, thêm `--hook`. Kiểm tra này chỉ xác nhận hồ sơ theo quy tắc của harness.

Mở thư mục **pixelgame** trong công cụ AI. Codex và Antigravity dùng AGENTS.md, Claude Code đọc CLAUDE.md, Copilot đọc .github/copilot-instructions.md. Bộ cài giữ hướng dẫn hiện có của dự án. Nếu báo file runtime đã khác bản nguồn, xem diff trước khi cập nhật.

## Làm một task từ đầu đến cuối

**1. Giao việc bằng ngôn ngữ tự nhiên.** Ví dụ: “Trong pixelgame, sửa lỗi nút Restart khi chưa có lượt chơi. Giữ nguyên điểm cao và chạy test cho cả lượt đầu lẫn lượt chơi lại.” Chỉ rõ hành vi mong muốn, ràng buộc và cách nhận biết đã xong. Người dùng thường chỉ cần đọc kết quả cuối.

**2. Agent xác định phạm vi.** Gate nhận đường dẫn và loại thay đổi. Với thay đổi thông thường, Lite có thể hoàn thành trong chat khi chạm 1–8 file, theo dõi ở 9–20 file, và chuyển Full từ 21 file. Rủi ro hoặc yêu cầu review có thể nâng mức sớm hơn. Khi có đề nghị sửa thêm ngoài phạm vi, đánh giá lại trước khi tiếp tục.

**3. Kiểm chứng.** Yêu cầu tái hiện lỗi trước khi sửa, chạy test mục tiêu và rà diff. Với lỗi biên, chỉ rõ đầu vào và kết quả mong đợi. Ví dụ mảng có shape (0, 3) phải giữ nguyên cả hai chiều. Khi kết thúc, đọc lệnh test thực tế và những trường hợp còn thiếu.

Các ví dụ sau chạy từ gốc repo đã cài. Thay đường dẫn, symbol và lệnh test bằng giá trị thật của dự án:

~~~powershell
$cli = ".skill-harness/scripts/harness_cli.py"
python $cli inspect --find restart_game src
python $cli inspect --range src/game.py 30 70
python $cli gate src/game.py tests/test_game.py --kind bug --self-check
~~~

Dùng inspect để tìm tên hàm trước, rồi đọc đúng vùng source và test. Mỗi lần gọi giới hạn 4.000 ký tự. Khi gate trả lightweight và track_records là false, chạy test, kiểm tra diff và báo trong chat. Có thể dùng ngay memory_context nếu gate trả về ghi chú phù hợp.

## Tạm dừng và nối phiên

Dùng cùng slug dự án và cùng mã task giữa các phiên. Khi tạm dừng, nói: “Lưu handoff cho RESTART-01: đã tái hiện lỗi ở lượt đầu, bước tiếp theo là chạy test Restart sau khi reset điểm.” Mở chat mới và nói: “Tiếp tục RESTART-01 của pixelgame từ handoff. Kiểm tra trạng thái hiện tại trước khi sửa.”

| Hồ sơ trong .skill-harness/projects/pixelgame/ | Nội dung nên lưu |
|---|---|
| handoff.md | Mục tiêu, trạng thái đã kiểm chứng, file liên quan và bước tiếp theo. Giới hạn Lite 1.400 ký tự, Full 2.000 ký tự |
| memory.md | Quy tắc có thể dùng cho nhiều task, kèm đường dẫn hoặc bằng chứng. Chỉ ghi khi có bài học mới |
| code-review.md | Phát hiện và kết quả nghiệm thu của bản sửa được gửi review |

Với issue mới trong cùng module, dùng memory để định vị code và tái hiện lỗi mới. Với task đang dang dở, agent có thể lấy lại context qua gate:

~~~powershell
python $cli gate src/game.py tests/test_game.py --kind bug --self-check --project pixelgame --task RESTART-01 --resume --auto-start
~~~

## Khi cần Full

Nói: “Dùng Full cho RESTART-01, kiểm tra độc lập rằng Restart giữ điểm cao ở cả lượt đầu và lượt chơi lại.” Để chạy Reviewer tự động, cần Git và Codex CLI có quyền chạy model. Ví dụ cho một dự án Python dùng pytest:

~~~powershell
python $cli gate src/game.py tests/test_game.py --kind logic --require-review --project pixelgame --task RESTART-01 --auto-start
python $cli review --project pixelgame --task RESTART-01 --workspace . --request "Restart preserves high score" --path src/game.py --path tests/test_game.py --check python "python -m pytest tests/test_game.py"
python $cli finish pixelgame --profile full
~~~

Agent chạy review sau khi sửa. Khai báo đủ các file của task và test tương ứng. Chạy finish sau APPROVED. Nếu Reviewer yêu cầu thay đổi, sửa phát hiện rồi gửi lại candidate mới. Nếu review đang chạy, chờ lượt hiện tại. Khi hết số vòng review, lưu điểm cần quyết định vào handoff.

## Đọc kết quả benchmark

Trong lượt v1.1 gần nhất trên sympy__sympy-23117, cả ba profile pass bài chính thức và đều trượt phép thử bổ sung về shape có chiều bằng zero.

| Profile | Tổng token | Uncached input | Giây | Shell calls |
|---|---:|---:|---:|---:|
| Direct | 103.137 | 24.361 | 30,84 | 5 |
| Lite | 227.253 | 24.081 | 68,58 | 7 |
| Full, gồm Reviewer | 416.501 | 30.424 | 124,91 | 15 |

Lite tiết kiệm 280 uncached input token so với Direct trong lượt này, nhưng dùng hơn gấp đôi tổng token và thời gian. Chọn Full khi cần review độc lập hoặc dấu vết nghiệm thu. Một lượt trên một issue chưa đủ để ước lượng lợi ích trung bình hay chi phí API. Xem thêm các lượt N=3 và các bài nối phiên trong [kết quả benchmark](benchmarks/results.md).
