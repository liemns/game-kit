# GameKit

<img src="assets/gamekit.png" alt="GameKit" width="128" height="128">

Khung plugin game dùng chung cho **Codex, Gemini CLI và Claude Code**. Python 3.10+, không cần thư viện Python bên ngoài.

## Có gì

- 14 skill ngắn: bootstrap, art direction, UI reskin, 3D, runtime, QA, monetization và chuẩn hóa/review code.
- Một lõi tiêu chuẩn, một nguồn skill cho ba agent; không sao chép ba bộ hướng dẫn.
- Project profile JSON có schema; task có scope, tiêu chí nghiệm thu, khóa phiên bản và handoff.
- Kiểm tra cập nhật chỉ lấy metadata GitHub release, cache 24 giờ; không tải/cài bản mới.
- Runner cho các lệnh kiểm tra đã cấu hình, báo cáo gọn; xác minh revision, phạm vi và SHA-256 bằng chứng.
- Hai art profile mẫu: stylized low-poly và pixel art. Chúng là đề xuất, chưa phải art direction đã duyệt.

## Bắt đầu

Chạy các lệnh sau từ thư mục GameKit. Thay đường dẫn game bằng đường dẫn thật; không chạy nguyên giá trị ví dụ.

~~~powershell
python tools/gamekit.py validate-plugin
python -m unittest discover -s tests -v
python tools/gamekit.py init-project --project "D:/Games/MyGame"
~~~

Điền các file .gamekit/*.json trong game, chọn quyết định thật và đánh dấu approval phù hợp. Cấu hình formatter/linter/compiler vẫn nằm ở vị trí chuẩn của công cụ; code-standards.json chỉ tham chiếu chúng. Commit cấu hình trước khi tạo task.

~~~powershell
python tools/gamekit.py init-task --project "D:/Games/MyGame" --task UI-001 --skill ui-reskin --goal "Reskin shop theo art direction đã duyệt" --allow "Assets/Game/UI/Shop/**"
~~~

Điền acceptance trong .gamekit/tasks/UI-001/brief.json, ví dụ:

~~~json
[
  {
    "id": "UI-01",
    "criterion": "Shop hiển thị đúng tokens và tương tác mua vẫn hoạt động ở các kích thước mục tiêu",
    "required": true,
    "kind": "runtime"
  }
]
~~~

Chỉ sau khi phạm vi và tiêu chí đã được thống nhất:

~~~powershell
python tools/gamekit.py seal-task --project "D:/Games/MyGame" --task UI-001
python tools/gamekit.py preflight --project "D:/Games/MyGame" --skill ui-reskin --task UI-001
~~~

Preflight trả danh sách context cần đọc và trạng thái cập nhật. READY chỉ có nghĩa cấu trúc hợp lệ; agent vẫn phải giải quyết các quyết định proposal liên quan trước khi sửa.

Mỗi lần gọi skill phải chạy preflight. Đây là quy ước được nhúng trong từng SKILL.md, **không phải hook bắt buộc do mọi host cung cấp**. Không bảo đảm host tự chọn skill. Khi Python/công cụ không có sẵn, agent phải báo phần kiểm tra bị chặn.

## Kiểm tra và bàn giao

checks.json chứa các check có id, argv là mảng và timeout_seconds. Chỉ thêm các lệnh đã hiểu và được phép thực thi; chạy với shell=False không làm một chương trình tùy ý trở nên an toàn.

~~~powershell
python tools/gamekit.py run-checks --project "D:/Games/MyGame" --task UI-001 --check compile
python tools/gamekit.py hash "D:/Games/MyGame/.gamekit/tasks/UI-001/evidence/shop.png"
python tools/gamekit.py verify-task --project "D:/Games/MyGame" --task UI-001
~~~

compile là ID ví dụ, chưa được cấu hình sẵn. Không có check engine mặc định được giả lập là đạt.

Ghi kết quả trong handoff.json; mỗi criterion có id, status, evidence. Đường dẫn evidence tính từ thư mục evidence/ của task, dùng dấu /. Mỗi bằng chứng có SHA-256. Với WAIVED hoặc NOT_APPLICABLE, cần reason và approval_ref dẫn đến quyết định của chủ dự án.

Để verify-task đạt: task đã seal, cấu hình/plugin không đổi, Git HEAD đúng revision, working tree sạch, changed_files đúng diff từ baseline và nằm trong scope, tiêu chí bắt buộc đạt hoặc có ngoại lệ, bằng chứng khớp hash. Chạy lại các required_checks sau commit cuối để kết quả mang đúng revision.

Validator kiểm tra cấu trúc và tính nhất quán, không xác thực độc lập danh tính người duyệt hay chất lượng ảnh/log. Con người vẫn phải duyệt nội dung bằng chứng.

Task/evidence/cache được bỏ qua Git trong game theo mặc định; dùng lưu trữ artifact riêng nếu cần chia sẻ. Không bỏ secrets vào log.

## Cập nhật tiết kiệm token

gamekit.json có:

- repository: liemns/game-kit, tương ứng https://github.com/liemns/game-kit.
- update.enabled: true.
- update.interval_hours: 24.
- update.timeout_seconds: 3.
- update.auto_install: false, không được bật trong scaffold này.

~~~powershell
python tools/gamekit.py update-check --project "D:/Games/MyGame"
python tools/gamekit.py update-check --project "D:/Games/MyGame" --offline
python tools/gamekit.py update-check --project "D:/Games/MyGame" --force
~~~

Chỉ gọi GitHub releases/latest cho bản stable x.y.z. Không cần token GitHub; không nhận URL tùy ý hay redirect, không tải artifact, không chạy nội dung remote. Cả lỗi mạng/rate limit đều được cache 24h để tránh gọi lặp. --force chủ động bỏ qua TTL; --offline không gọi mạng.

Nguồn chưa cấu hình trả UNCONFIGURED; repo chưa có release trả UNAVAILABLE. Không thể kiểm tra bản mới thật trước khi có repo và release công khai.

Task lock lưu phiên bản và hash nguồn GameKit. Thay source/config/brief giữa task bị phát hiện và chặn tiếp tục; dùng bản đã khóa hoặc bắt đầu task mới sau khi thống nhất migration. Cơ chế này không thể ngăn phần mềm host tự cập nhật plugin bên ngoài GameKit.

Cache cập nhật tách theo dự án, có thể có một request mỗi dự án trong 24h. Khi nhiều tiến trình cùng hết cache, có thể phát sinh request trùng; ghi cache dùng thay thế file nguyên tử.

## Cài thử theo nền tảng

Không có lệnh bên dưới nào đã được tự chạy để cài vào tài khoản của bạn.

Claude Code: chạy từ GameKit bằng lệnh sau để thử gói local:

~~~powershell
claude --plugin-dir .
~~~

Có marketplace local trong .claude-plugin/marketplace.json. Sau khi mã nguồn được đẩy lên repo, cài marketplace bằng lệnh sau trên phiên bản Claude Code hỗ trợ cú pháp này:

~~~text
/plugin install gamekit --marketplace liemns/game-kit
~~~

Cần xác minh cài đặt thực tế trên phiên bản CLI mục tiêu; scaffold chưa được smoke-test trong phiên làm việc Claude.

Gemini CLI: chạy lệnh sau từ GameKit để phát triển local:

~~~powershell
gemini extensions link .
~~~

Gemini không có sẵn trong môi trường kiểm tra hiện tại; cần kiểm thử thực tế. Không khẳng định các ứng dụng Gemini web/app hỗ trợ gói này.

Codex: có manifest tương thích .codex-plugin/plugin.json và marketplace local .agents/plugins/marketplace.json. Dùng quy trình marketplace của phiên bản Codex mục tiêu. Chưa đăng ký vào cấu hình global, chưa publish vào directory.

Tất cả dùng skills/, core/ và tools/ tại root. Không thêm engine MCP server giả, không nhúng thông tin xác thực.

Nguồn định dạng:
- https://developers.openai.com/plugins/build/plugins
- https://geminicli.com/docs/extensions/reference/
- https://code.claude.com/docs/en/plugins/manifest-reference

## Giới hạn của khung

- Engine adapters mới mô tả capability; chưa có tích hợp Unity/Godot/Unreal/Blender đã kiểm thử.
- Architecture guard và review là hướng dẫn; chưa có bộ phân tích dependency riêng cho từng ngôn ngữ.
- SonarQube/PR Review Toolkit/Superpowers là lựa chọn ngoài, chưa cài, chưa bundle; xem core/auditors.md.
- Không có cơ chế cập nhật/cài đặt tự động hoặc bộ điều phối nhiều agent.
- Bộ JSON Schema dùng nội bộ chỉ thực thi type, enum, required, properties, additionalProperties, items, minItems, minLength, pattern, minimum và maximum. Không dùng như validator JSON Schema tổng quát.
- Bộ tests là kiểm tra công cụ offline; evaluations/scenarios.jsonl là tình huống chờ đánh giá hành vi trên từng agent.

## Trước khi công khai

Repo đã cấu hình là https://github.com/liemns/game-kit, tác giả/owner là liemns và CODEOWNERS là @liemns. GameKit dùng MIT; bật branch protection cùng required CI bằng tài khoản chủ dự án. Chỉ người bạn mời có write access; người ngoài vẫn có thể fork/gửi PR đề xuất. Không có quy tắc hosting nào đã được áp dụng từ workspace này.

GameKit được phát hành theo [MIT License](LICENSE), copyright 2026 liemns. Xem governance/CONTRIBUTING.md về quyền đóng góp.
