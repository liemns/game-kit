# GameKit

<img src="assets/gamekit.png" alt="GameKit" width="128" height="128">

Khung plugin game dùng chung cho **Codex, Gemini CLI và Claude Code**. Python 3.10+, không cần thư viện Python bên ngoài.

## Có gì

- 17 skill cho bootstrap, đặt tên game, art direction, UI reskin, 3D (bao gồm origami papercraft và sharp voxel), runtime, QA, monetization và chuẩn hóa/review code.
- Một lõi tiêu chuẩn, một nguồn skill cho ba agent; không sao chép ba bộ hướng dẫn.
- Project profile JSON có schema; task có scope, tiêu chí nghiệm thu, khóa phiên bản và handoff.
- Tự kiểm tra phiên bản trên main, cache 24 giờ; tự cập nhật qua CLI của host khi dự án không có task mở.
- Runner cho các lệnh kiểm tra đã cấu hình, báo cáo gọn; xác minh revision, phạm vi và SHA-256 bằng chứng.
- Bốn art profile mẫu: stylized low-poly, pixel art, origami papercraft và sharp voxel. Chúng là đề xuất, chưa phải art direction đã duyệt.

### Workflow của team

| Skill | Dùng khi |
|---|---|
| `pro-team-game-naming` | Đặt tên game và kiểm tra trùng trên App Store, Google Play. |
| `pro-team-3d-reskin` | Đổi màu, vật liệu và theme 3D trong playable Three.js một file HTML. |
| `pro-team-ui-reskin` | Reskin UI theo reference của Artist và duyệt qua UI Preview Gallery. |
| `monetization` | Thiết kế hoặc audit monetization TikTok Mini Games và Android theo preset của Gameflix v4.0.0. |
| `runtime-validation` | Chẩn đoán runtime, đo hiệu năng và xác minh bản build. Quy trình TikTok có case study Send Me Flying về lần tối ưu của Antigravity và các bản sửa tiếp theo. |

Preflight liệt kê tài nguyên đi kèm của các workflow này trong `skill_resources`. Cài dependency cho công cụ của skill khi cần. CLI GameKit vẫn chỉ dùng thư viện chuẩn Python.

Khi bắt đầu task đồ hoạ, GameKit gợi ý người dùng gửi ảnh hoặc link tham chiếu. Nếu chưa có ref phù hợp, agent tự tìm qua web, ghi nguồn và tiếp tục theo art direction của dự án.

## Bắt đầu

Chạy các lệnh sau từ thư mục GameKit. Thay đường dẫn game bằng đường dẫn thật; không chạy nguyên giá trị ví dụ.

~~~powershell
python tools/gamekit.py validate-plugin
python -m unittest discover -s tests -v
python tools/gamekit.py init-project --project "D:/Games/MyGame"
~~~

Điền các file .gamekit/*.json trong game, chọn quyết định thật và đánh dấu approval phù hợp. Cấu hình formatter/linter/compiler vẫn nằm ở vị trí chuẩn của công cụ; code-standards.json chỉ tham chiếu chúng. Commit cấu hình trước khi tạo task.

~~~powershell
python tools/gamekit.py init-task --project "D:/Games/MyGame" --task UI-001 --skill pro-team-ui-reskin --goal "Reskin shop theo art direction đã duyệt" --allow "Assets/Game/UI/Shop/**"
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
python tools/gamekit.py preflight --project "D:/Games/MyGame" --skill pro-team-ui-reskin --task UI-001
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

## Tự cập nhật tiết kiệm token

Từ GameKit 0.1.2, preflight tự kiểm tra gamekit.json trên nhánh main của liemns/game-kit, tối đa mỗi 24 giờ cho mỗi dự án. Khi có version stable mới và không có task mở, nó tự gọi trình quản lý plugin tương ứng:

- Codex: refresh marketplace chứa bản đã cài, sau đó cài phiên bản mới của gamekit.
- Claude Code: refresh marketplace chứa bản đã cài, sau đó update gamekit.
- Gemini CLI: update extension gamekit.

Không tự cài CLI còn thiếu; không sửa trực tiếp cache plugin, không chạy script từ metadata remote, không bỏ qua trust/consent hoặc quyền của ứng dụng. Trên Windows, Gemini dạng npm được gọi qua node và entry JS chính thức, không qua shell/batch.

**Đây là cập nhật khi gọi skill, không phải realtime hoặc chạy nền khi ứng dụng đã đóng.** Nếu ứng dụng cần reload, preflight trả RELOAD_REQUIRED và dừng bước sửa đổi; reload plugin hoặc mở phiên mới rồi gọi lại skill. Phần lõi và luồng Codex được kiểm tra tại đây; adapter Claude/Gemini có unit tests nhưng vẫn cần smoke-test thực tế trên các host đó.

gamekit.json mặc định đặt update.enabled=true, auto_install=true, source=main, interval_hours=24. Chỉ lấy metadata bản stable x.y.z; không cần GitHub Release. Khi phát hành, phải tăng version đồng bộ trong gamekit.json và ba manifest rồi push. Commit không tăng version không kích hoạt cài bản mới. Có thể chọn source=release nếu muốn chỉ phát hành qua GitHub Releases.

~~~powershell
python tools/gamekit.py update-check --project "D:/Games/MyGame"
python tools/gamekit.py update-check --project "D:/Games/MyGame" --offline
python tools/gamekit.py update-check --project "D:/Games/MyGame" --force
~~~

update-check chỉ kiểm tra; preflight mới tự cài. Để tắt cài tự động, đặt GAMEKIT_AUTO_UPDATE=0 cho tiến trình. --offline không kiểm tra mạng hay cài đặt. Cache lỗi metadata và lần cài thất bại giữ 24 giờ; lỗi không chặn sử dụng bản hiện tại. Cache nội bộ được ghi nguyên tử, bước cài có khóa tránh chạy trùng.

Task đang gọi hoặc bất kỳ task mở nào trong .gamekit/tasks của dự án đều làm hoãn cập nhật. verify-task đạt sẽ ghi completion.json. Nếu chủ dự án hủy một task, đóng nó bằng:

~~~powershell
python tools/gamekit.py close-task --project "D:/Games/MyGame" --task UI-001 --reason "Owner cancelled this task"
~~~

Guard này chỉ biết task của dự án đang gọi, không biết các dự án khác hay cập nhật do chính host chạy độc lập. Không bật thêm native auto-update nếu cần giữ guard này làm điểm điều phối duy nhất. Task lock vẫn phát hiện thay đổi GameKit/config/brief và chặn tiếp tục khi sai baseline.

Không tự cập nhật bản checkout dùng để phát triển GameKit. Người đang dùng 0.1.1 trở xuống cần nâng lên 0.1.2 một lần để nhận cơ chế mới; từ đó không cần tự gõ lệnh update cho mỗi bản mới. Chính sách quản trị hoặc quyền của host vẫn có thể yêu cầu người dùng xác nhận.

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
- Tự cập nhật cần CLI của host và quyền chạy lệnh; không có bộ điều phối nhiều agent.
- Bộ JSON Schema dùng nội bộ chỉ thực thi type, enum, required, properties, additionalProperties, items, minItems, minLength, pattern, minimum và maximum. Không dùng như validator JSON Schema tổng quát.
- Bộ tests là kiểm tra công cụ offline; evaluations/scenarios.jsonl là tình huống chờ đánh giá hành vi trên từng agent.

## Trước khi công khai

Repo đã cấu hình là https://github.com/liemns/game-kit, tác giả/owner là liemns và CODEOWNERS là @liemns. GameKit dùng MIT; bật branch protection cùng required CI bằng tài khoản chủ dự án. Chỉ người bạn mời có write access; người ngoài vẫn có thể fork/gửi PR đề xuất. Không có quy tắc hosting nào đã được áp dụng từ workspace này.

GameKit được phát hành theo [MIT License](LICENSE), copyright 2026 liemns. Xem governance/CONTRIBUTING.md về quyền đóng góp.
