# Pro Team UI Reskin

Reskin UI được chỉ định trong game hiện có. Artist định hướng, kiểm tra trực quan và phê duyệt. AI phân tích reference ban đầu, đề xuất concept, triển khai source sau khi concept được duyệt, đồng bộ nhóm và kiểm tra kỹ thuật. Giữ gameplay, save data, giá, unlock, phần thưởng, callback và luồng tương tác. Chỉ suy ra chi tiết nhỏ theo chuẩn hiện có. Mọi chỉnh sửa UI ngoài yêu cầu cần có căn cứ từ phạm vi đồng bộ được mô tả dưới đây.

## Gate duyệt concept và reference mới

Mục này đứng trên mọi bước khác. "Tự làm hết", "tự chọn" hoặc lời giao việc tương tự không mở gate.

- **Khi nào cần gate.** Task đặt ra hoặc đổi hướng visual: reskin mới, nhóm UI chưa có concept được duyệt trong `concept.md`, hoặc user đổi theme. Task chỉ sửa trong concept và Design System đã duyệt (feedback kích thước, căn chỉnh, lỗi hiển thị) đi thẳng từ bước 4 trong đúng phạm vi đó.
- **Trước khi gate mở**, chỉ được đọc, chụp screenshot, phân tích và tạo concept. Không sửa source, asset, token, prefab hay stylesheet, không ghi chuẩn vào Design System và không cập nhật Gallery.

| Bước gate | Hiển thị cho user | Mở bằng | Tiếp theo |
|---|---|---|---|
| A. Chọn concept | 3 ảnh concept đánh số 1-3, mỗi ảnh một dòng pitch | user nêu số ("chọn số 2") | Bước B |
| B. Bắt đầu reskin | tóm tắt concept đã chọn: palette, font, chất liệu, màn hình và nhóm UI sẽ sửa, những gì giữ nguyên | **"bắt đầu reskin"** hoặc xác nhận thuần | Bước 4 |

Một bước gate chỉ mở khi tin nhắn cuối của AI kết thúc bằng câu hỏi của bước đó và user trả lời đúng:
- Bước A cần một số 1-3. "ok" không kèm số chưa phải lựa chọn; hỏi lại số mấy.
- Bước B cần xác nhận thuần ("bắt đầu reskin" / "bat dau reskin", "ok", "duyệt", "chốt", "làm đi", "bắt đầu", "yes", "go"), không kèm yêu cầu sửa và không kèm ảnh mới.
- Xác nhận kèm yêu cầu sửa ("số 2 nhưng nút đổi xanh", "ok nhưng font đậm hơn") là yêu cầu sửa: sửa concept, hiển thị lại và hỏi lại đúng câu của bước đó, bao nhiêu vòng cũng được.
- Một xác nhận chỉ mở bước đang hỏi, không mở bước sau: "số 2, bắt đầu reskin" chỉ mở Bước A.

Kết thúc tin nhắn bằng câu hỏi của bước, bằng tiếng Việt, rồi dừng:
- Bước A: "Bạn chọn concept số mấy (1/2/3)?"
- Bước B: "Duyệt thì nói **bắt đầu reskin** (hoặc ok / duyệt / chốt / làm đi) để mình thực thi."

**Reference mới.** Bất cứ khi nào user gửi ảnh hoặc link reference mới, kể cả trong cùng tin nhắn có "ok" hoặc "bắt đầu reskin", reference thắng: dừng bước hiện tại và không triển khai.
1. Chuyển ảnh concept hiện tại vào `round-<n>/` (n trống tiếp theo) để không mất gì. Chép reference vào `refs/` và cập nhật `concept.md`: reference mới thay reference cũ trừ khi user nói thêm hoặc kết hợp ("thêm", "kết hợp"); giữ đường dẫn cũ trong lịch sử.
2. Mọi lựa chọn và xác nhận gate trước đó của phạm vi bị ảnh hưởng mất hiệu lực. Tạo 3 concept mới là biến thể của reference (ví dụ bám sát reference, đậm hơn, ấm hoặc lạnh hơn) rồi chạy lại Bước A và Bước B.
3. Nếu đang triển khai dở (đã qua Bước B): dừng sửa ngay và không tự revert phần đã làm. Sau khi concept mới được duyệt, làm lại theo hướng mới; scope đã Approve trong Gallery bị sửa sẽ chuyển thành Modified.
4. Nếu user chỉ rõ reference cho một nhóm hoặc màn hình ("ref cho popup shop"), chỉ phạm vi đó qua gate lại; nhóm khác giữ concept đã duyệt.

Có hai tầng duyệt. Gate concept mở bằng chat và chỉ cho phép bắt đầu làm. Kết quả triển khai chỉ được phê duyệt bền vững bằng nút Approve trong Gallery (bước 8). Token rút ra từ concept là đề xuất cho đến khi đó.

## Quy trình 8 bước

1. **Đọc dự án và xác định phạm vi.** Đọc bàn giao, source, build và hệ UI ở mức tổng quan một lần. Ghi lại bản gốc, công nghệ, điểm vào, tài nguyên dùng chung và lệnh build/run. Mỗi lần tiếp theo chỉ đọc sâu nhóm, state, màn hình, token, dependency và trạng thái duyệt bị ảnh hưởng. Phân biệt yêu cầu trực tiếp với tài liệu và hình tham khảo. Đọc `concept.md` của phạm vi nếu có để biết gate đã mở chưa.
2. **Phân tích reference.** Xem ảnh chưa gán vai trò như một moodboard chung. Tôn trọng vai trò từng ảnh khi Artist chỉ định. Áp dụng Analyze Once – Reuse – Verify. Trích thông số một lần, lưu để dùng lại, kiểm tra thông số bằng công cụ và giao đối chiếu trực quan cho Artist. Đọc [reference và asset](references/reference-assets.md) khi nhận mẫu mới hoặc sản xuất asset.
3. **Gate concept.** Bỏ qua khi phạm vi đã có concept được duyệt và task không đổi hướng visual. Nếu không, làm theo mục Gate ở trên:
   - Chọn một màn hình đại diện, là màn hình chứa nhiều UI thuộc phạm vi nhất, và chụp screenshot thật từ build hoặc runtime. Nếu phạm vi gồm các màn hình rất khác nhau (ví dụ HUD gameplay và popup shop), mỗi concept có tối đa 2 ảnh cùng một hướng. Khi không chạy được build để chụp, báo giới hạn và dùng screenshot user cung cấp hoặc hỏi.
   - Mỗi concept là bản sửa trên screenshot thật, không vẽ tự do. Giữ bố cục, vị trí, kích thước tương đối và số lượng phần tử UI; chỉ đổi style (palette, chất liệu, shape, font, kiểu icon). Loại và tạo lại ảnh làm xê dịch, thêm hoặc bớt phần tử. Chữ và số trong ảnh chỉ để minh hoạ, không phải spec. Kèm một dòng pitch: tên hướng, họ màu, chất liệu.
   - Có reference: 3 concept là biến thể của reference. Chưa có: làm theo quy tắc reference chung, rồi đưa 3 hướng khác nhau phù hợp game và art direction đã duyệt.
   - Công cụ tạo ảnh: hỏi một lần và ghi vào `concept.md` dịch vụ nào được nhận screenshot và reference của game (công cụ tạo ảnh có sẵn của Codex, OpenAI API, Gemini qua `ck:ai-multimodal`), hoặc chỉ viết prompt. Mặc định là công cụ tạo ảnh có sẵn của Codex khi phiên hiện tại có, nếu không thì chỉ viết prompt để user dán vào ChatGPT kèm screenshot. Provider bên ngoài cần được cho phép cả provider lẫn ảnh gửi đi. Khi công cụ đã chọn không dùng được, báo lại và đưa prompt, không tự đổi provider.
   - Lưu vào `.gamekit/tasks/<task>/ui-concepts/`, hoặc `ui-concepts/` ở gốc dự án khi không có task: ảnh vòng hiện tại `concept-1.png` đến `concept-3.png`, các vòng cũ trong `round-<n>/`, reference trong `refs/` và `concept.md`. `concept.md` ghi phạm vi (nhóm, màn hình), pitch từng concept, reference cùng link nguồn và phần mỗi reference dùng để tham chiếu, công cụ tạo ảnh, số được chọn, tóm tắt Bước B, nguyên văn câu trả lời của user ở mỗi bước và thời điểm. Phiên sau đọc `concept.md` để biết gate đã mở cho phạm vi nào, không dựa vào lịch sử chat.
   - Chưa qua Bước B thì không sang bước 4.
4. **Tạo và duy trì UI Design System.** Khởi tạo từ [UI_DESIGN_SYSTEM.md](assets/templates/UI_DESIGN_SYSTEM.md) và lấy concept đã duyệt làm đầu vào. Đọc [nhóm UI và đồng bộ](references/design-system.md) cho mỗi nhóm cần sửa. Đọc [layout](references/layout.md) khi thay đổi hoặc kiểm tra bố cục, vùng chạm, responsive hoặc nội dung động. Lưu token mặc định đã điều chỉnh theo game và các chuẩn được Artist duyệt. Tách quy chuẩn đang đề xuất khỏi bản đã duyệt; token rút ra từ concept là đề xuất cho đến khi được Approve trong Gallery.
5. **Thay hoặc tạo asset.** Dùng Hybrid UI. Ưu tiên component/code và asset có sẵn cho chi tiết đơn giản. Dùng image asset hoặc sprite cho phần cần chất liệu và minh hoạ. Giữ tỷ lệ, alpha, vùng hiển thị và hiệu ứng ngoài biên. Tái sử dụng asset đã duyệt.
6. **Triển khai trực tiếp trong source.** Sửa module, prefab, stylesheet hoặc token thật trên một source chính. Tự đồng bộ thuộc tính dùng chung cho đúng nhóm khi yêu cầu thiết lập chuẩn mới. Giữ biến thể, thuộc tính ngoài yêu cầu và hành vi gốc. Cập nhật [UI Preview Gallery](references/gallery-approval.md) bằng component, asset và stylesheet thực của game.
7. **Xử lý feedback và QA.** Artist kiểm tra thị giác trong Gallery. AI xử lý lỗi nhỏ ngay và gom lỗi liên quan về style, layout hoặc cùng nhóm. Feedback đổi hướng visual hoặc kèm reference mới quay lại gate. Chạy [Technical QA](references/technical-qa.md) trên phạm vi thay đổi và dependency, rồi cập nhật Gallery. Chỉ đọc lại ảnh khi Artist gửi feedback cần đối chiếu hoặc thay reference liên quan.
8. **Build, bàn giao và quản lý duyệt.** Đọc [Gallery và Approval](references/gallery-approval.md) và [phiên bản và bàn giao](references/delivery.md). Chỉ nút Approve trong Gallery của Artist tạo phê duyệt bền vững. AI đọc lại dữ liệu dự án và chỉ chuyển phạm vi thay đổi sang trạng thái cần duyệt. Tạo checkpoint khi cả nhóm được duyệt hoặc trước thay đổi lớn. Loại Gallery và Approval khỏi bản release. Chỉ export HTML standalone khi được yêu cầu.

Duy trì [UI_APPROVALS.json](assets/templates/UI_APPROVALS.json) và ghi bài học có giá trị tái sử dụng trong [UI_LESSONS_LEARNED.md](assets/templates/UI_LESSONS_LEARNED.md). Khi thiếu source, build hoặc runtime, ghi chính xác giới hạn bằng chứng và những kiểm tra còn thiếu.
