# pro-team-3d-reskin

Skill reskin nhân vật và môi trường 3D cho game Three.js đóng gói một file HTML (kiểu `Skyforge_Playable_Toon_UI.html`, `sushi-harbor 3.html`, `hatch-drive-standalone.html`). Skill nhắm thị trường US (playable ad và TikTok Mini Games). Skill đọc tên game trong `<title>` và core gameplay, chọn skin thư viện, sinh ảnh concept bằng cách tô màu lại trên screenshot game và ảnh render skin để người dùng duyệt, rồi đổi màu nhân vật và môi trường. Model 3D giữ nguyên hình khối; người chơi mục tiêu mặc định là nam 18-34 mid-core (đổi được lúc duyệt key art). Kết quả là file `reskin_vN_<tên file gốc>.html` chơi được ngay. Gameplay, HUD/UI, icon 2D và âm thanh giữ nguyên.

Dùng được cả trên Codex/ChatGPT (chủ yếu) và Claude Code.

Phiên bản: **3.0.0** (xem [Thay đổi](#thay-đổi)).

## Cài đặt

1. Skill đi kèm plugin GameKit, nằm ở `skills/pro-team-3d-reskin` trong thư mục plugin. Không cần chép riêng vào `~/.codex/skills/` hay `~/.claude/skills/`.
2. Cài thư viện cho script (cần Node.js 20 trở lên), chạy trong thư mục skill của plugin:

```powershell
npm ci
```

3. Script chụp ảnh dùng Playwright 1.65.1 (trùng bản trong `SushiHarbor`). Nếu máy chưa có trình duyệt của Playwright, script tự dùng Chrome hoặc Edge có sẵn. Muốn cài riêng thì chạy:

```powershell
npx playwright install chromium
```

4. Thư viện nhân vật: skill hỏi đường dẫn thư mục thư viện (thư mục có `START_LOCAL.bat`, `skins/`, `pets/`) ở lần chạy đầu và lưu vào `config.local.json`. File này không đưa lên chung. Có thể đặt trước:

```powershell
node scripts/library.mjs set-path "D:\duong-dan\character-library"
```

Không có thư viện thì skill vẫn chạy, nhưng chỉ sửa trực tiếp các GLB đang có trong game.

5. Sinh ảnh:
   - Trong Codex: dùng công cụ sinh ảnh có sẵn.
   - Trong Claude Code: `scripts/gen-image.mjs` gọi `codex exec` (cần đăng nhập Codex bằng tài khoản ChatGPT), hoặc OpenAI API nếu có `OPENAI_API_KEY`.
   - Nếu cả hai không có: dùng skill Gemini `ck:ai-multimodal`, hoặc skill in prompt ra để bạn tự dán vào ChatGPT.

## Cách dùng

Gọi skill và đưa file game:

```
/pro-team-3d-reskin D:\GameflixProject\SushiHarbor\sushi-harbor 3.html
```

Skill hỏi bạn 1 lần lúc đầu, rồi dừng chờ duyệt ở 4 cổng. Nhân vật làm xong và chốt trước, môi trường làm sau:

0. **Intake** (sau khi phân tích game): skill tóm tắt game (title, lối chơi, camera, hướng màn hình, các vai) rồi hỏi gộp trong 1 tin: theme mong muốn, nhóm người chơi mục tiêu, phạm vi đổi (nhân vật / môi trường / vai nào), ảnh ref, công cụ sinh ảnh được phép nhận screenshot game (hoặc không dùng công cụ nào, chỉ in prompt). Mỗi câu có sẵn gợi ý, trả lời "ok" là dùng hết gợi ý. Câu nào đã nói trong lệnh gọi skill thì không hỏi lại; nói "tự làm hết" thì bỏ qua bước này (các cổng bên dưới vẫn giữ). Có ảnh ref thì cả 3 hướng key art đều là biến thể theo ảnh ref (chỉ lấy màu, chất liệu, mood; không lấy hình khối).
1. **Chọn 1 trong 3 ảnh key art**: 3 hướng theme và bảng màu khác nhau, đều là screenshot game được tô màu lại (ít nhất 1 hướng mang chất Mỹ). Mỗi hướng ghi rõ nhóm người chơi mục tiêu; bạn đổi nhóm, yêu cầu sinh lại hoặc trộn các hướng ngay ở bước này. Phải nói rõ số ("chọn số 2"); chỉ "ok" thì skill hỏi lại.
2. **Duyệt concept nhân vật**: mỗi vai là 1 ảnh theo bố cục [assets/character-review-format.webp](assets/character-review-format.webp): góc 3/4 to bên trái, rồi trước / nghiêng / sau, nền xám nhạt, không có chữ. Bạn nói **"bắt đầu reskin"** (hoặc ok / duyệt / chốt / làm đi) thì skill mới chọn animation và đổi màu model.
3. **Chốt nhân vật**: skill gửi render model thật (cùng bố cục, đặt dưới concept) và ảnh trong game có nhân vật mới. Nói **"chốt nhân vật"** (hoặc ok / chốt); muốn sửa thì nói phần cần sửa, sửa bao nhiêu vòng cũng được.
4. **Duyệt môi trường**: skill chụp game có nhân vật đã chốt, rồi đổi toàn bộ môi trường theo theme (nhân vật giữ nguyên). Nói **ok / chốt / duyệt** thì skill reskin môi trường, build và QA.

Câu vừa duyệt vừa đòi sửa ("ok nhưng áo đổi sang đỏ") thì skill sửa rồi hỏi lại. Chỉ đổi nhân vật: chốt nhân vật xong là build luôn. Chỉ đổi môi trường: bỏ cổng 2-3, cổng 4 chờ "bắt đầu reskin".

**Gửi ảnh ref mới giữa chừng** (kể cả kèm "ok"): skill dừng, cất concept cũ vào `concepts/round-<n>/`. Chưa chốt nhân vật: tạo lại 3 ảnh key art theo ref mới và đi lại từ cổng 1. Đã chốt nhân vật: ref chỉ áp cho môi trường, skill tạo 3 concept môi trường để bạn chọn số (nói "ref cho nhân vật" nếu muốn đổi lại nhân vật). Ref mới thay ref cũ, trừ khi bạn nói "thêm"/"kết hợp".

Cuối cùng skill gửi báo cáo kèm ảnh so sánh concept với game. Muốn sửa thêm thì yêu cầu, skill sẽ làm bản `reskin_v(N+1)`.

## Đầu ra

Cạnh file gốc:

```
reskin_v1_<file gốc>.html        bản chơi được
reskin/v1/
  asset-map.json                 bản đồ asset của file gốc
  intake.md                      câu trả lời lúc đầu (theme, người chơi, phạm vi, ảnh ref)
  refs/                          ảnh ref người dùng đưa
  concepts/                      ảnh key art và sheet
  characters/                    GLB skin/animation đã chọn hoặc tự làm, spec chỉnh sửa, ảnh render
  hooks/environment.js           quy tắc đổi môi trường
  runtime/reskin-runtime.js      thư viện hook (chép từ skill)
  reskin.json, build.cjs         cấu hình và script dựng lại (không cần skill)
  build-report.json              dung lượng, SHA-256, xác nhận code gameplay không đổi
  qa/                            ảnh chụp, ảnh so sánh, qa-report.json
  report.md                      báo cáo cho người dùng
```

Dựng lại sau khi sửa hook hoặc GLB:

```powershell
node reskin/v1/build.cjs
```

## Các ràng buộc skill tự kiểm

- Không sửa file gốc. Code game phải giống hệt bản gốc sau khi che base64 và bỏ hook; `build.cjs` dừng lại nếu khác.
- Dung lượng tăng tối đa 10%. Draw call và tam giác tăng tối đa 20% (QA đo).
- Không đổi vị trí, collision hay hitbox; không đổi tên game.
- Mặc định chỉ đổi màu: nhân vật đổi màu và độ bóng từng material; môi trường đổi màu, phủ texture pixel vẽ bằng code, đổi màu trời và ánh sáng. Gỡ phần, thêm phụ kiện, scale xương ±20% hay thêm đồ trang trí chỉ làm khi bạn yêu cầu. Không nặn lại mesh, không đổi rig.
- Nội dung an toàn cho quảng cáo US: không súng trông như thật, không biểu tượng tôn giáo/chính trị/quân đội, không giống IP hay logo có thật, NPC đa dạng màu da và giới tính (xem `references/us-art-direction.md`).

## Script

| Script | Việc |
|---|---|
| `scripts/analyze-html.mjs` | Phân tích HTML: script, điểm hook, asset nhúng, GLB (rig, animation, material), kiểu môi trường |
| `scripts/library.mjs` | Lưu đường dẫn thư viện, lập catalog, đọc server `START_LOCAL`, tải nhân vật gốc 81 animation |
| `scripts/glb-edit.mjs` | Xem và sửa GLB nhân vật theo file spec |
| `scripts/anim-pack.mjs` | Gói animation: giữ clip cần, đổi tên theo vai, tự tạo clip keyframe |
| `scripts/render-glb.mjs` | Chụp model trước/nghiêng/sau, đặt cạnh ảnh ref; `--clean --aspect 3:2` cho ảnh gốc concept (không chữ, 1536x1024) |
| `scripts/palette.mjs` | Lấy bảng màu từ ảnh concept |
| `scripts/gen-image.mjs` | Sinh/chỉnh ảnh qua Codex CLI hoặc OpenAI API (ảnh `--ref` đầu tiên là ảnh được chỉnh; mặc định dọc 1024x1536) |
| `scripts/build-reskin.cjs` | Build bản reskin (chép thành `build.cjs`) |
| `scripts/qa.mjs` | Chơi thử headless: lỗi console, draw call, animation, ảnh chụp, kiểm kê material; `--clean` chụp riêng cảnh 3D không HUD (2:3 và 3:2) làm ảnh gốc concept; `--probe "#hex,..."` tô từng màu thành magenta để biết màu đó là bề mặt nào và đổi màu có lên hình không; với `--original` thì kiểm "visible change" (cảnh báo nếu dưới 15% khung 3D đổi), draw call đo ở góc nhìn cố định trước khi chơi |
| `assets/reskin-runtime.js` | Thư viện hook chèn vào game (`window.ReskinKit`) |

Tài liệu cho agent nằm trong `references/`: hướng art thị trường US (`us-art-direction.md`: nhóm người chơi, 6 bảng màu, theme bank, an toàn quảng cáo), định dạng game, quy trình nhân vật, quy trình môi trường, mẫu prompt, mẫu báo cáo.

## Bảo trì

- **Game mới có kiểu dựng khác**: thêm một dòng vào bảng “Known families” và mục “Game constraints” trong `references/game-formats.md`. Ví dụ game tự gộp nhân vật như `LibrarySkinMerged` của Skyforge, hoặc lớp toon chép material như `toon.js`.
- **Thư viện đổi cấu trúc thư mục hoặc API**: sửa `scripts/library.mjs` (hằng `CATEGORY_FOLDERS`, hàm `fromApi`).
- **Bộ animation gốc đổi**: cập nhật danh sách clip trong `references/character-pipeline.md`.
- **Tên model OpenAI đổi**: truyền `--model` cho `gen-image.mjs`, đặt biến môi trường `OPENAI_IMAGE_MODEL`, hoặc sửa danh sách mặc định (`gpt-image-1.5`, rồi `gpt-image-1`).
- **Đổi hướng thị trường hoặc bảng màu**: sửa `references/us-art-direction.md`.
- **Nâng Playwright**: cập nhật cả trình duyệt (`npx playwright install chromium`) vì mỗi bản Playwright cần đúng một bản Chromium.
- Thử lại sau mỗi thay đổi: chạy `analyze-html.mjs` và `qa.mjs --inventory` trên 3 game mẫu, rồi build thử một bản reskin.

## Thay đổi

### 3.0.0

Đổi luồng duyệt (không tương thích với quy trình 2.x):

- **4 cổng duyệt thay cho 2 lần duyệt**: chọn key art (phải nói rõ số) → duyệt concept nhân vật (nói **"bắt đầu reskin"**) → chốt nhân vật thật trong game → duyệt concept môi trường. Skill không chạy bước nào sau cổng khi chưa có câu xác nhận. Câu vừa duyệt vừa đòi sửa thì skill sửa rồi hỏi lại. "Tự làm hết" chỉ bỏ qua intake, không bỏ qua cổng nào.
- **Nhân vật trước, môi trường sau**: nhân vật được đổi màu và chốt trước. Skill build một bản tạm chỉ có nhân vật mới (`reskin/vN/preview-characters.html`), chụp ảnh sạch từ bản đó, rồi concept môi trường sửa trên ảnh này: môi trường đổi theo theme, nhân vật giữ y nguyên. Sau khi chốt, các bước môi trường không được sửa nhân vật.
- **Ảnh ref gửi giữa chừng**: skill dừng ngay (kể cả tin nhắn kèm "ok"), cất concept cũ vào `concepts/round-<n>/`. Chưa chốt nhân vật: tạo lại 3 key art theo ref và đi lại từ cổng 1. Đã chốt nhân vật: ref chỉ áp cho môi trường, skill tạo 3 concept môi trường để chọn số. Ref mới thay ref cũ, trừ khi bạn nói "thêm"/"kết hợp".
- **Bố cục review nhân vật**: mọi ảnh nhân vật (concept và render thật) theo [assets/character-review-format.webp](assets/character-review-format.webp): góc 3/4 to bên trái, rồi trước / nghiêng / sau, nền xám nhạt, không chữ.
- Bước mới: Step 7 là concept môi trường, Step 8 là build môi trường, Step 9 là build và QA, Step 10 là báo cáo.

Script:

- `render-glb.mjs`: `--layout review` render theo bố cục review (ô dọc, góc 3/4 lớn hơn, đèn đi theo camera để góc sau không bị tối); thêm `--ref` thì concept nằm trên, model thật nằm dưới.

### 2.1.0

- **Bước intake (Step 0.5)**: sau khi phân tích game, skill hỏi gộp trong 1 tin về theme, nhóm người chơi, phạm vi đổi và ảnh ref, mỗi câu có gợi ý sẵn. Câu trả lời lưu trong `reskin/vN/intake.md`. Có ảnh ref thì cả 3 hướng key art là biến thể theo ref.

### 2.0.0

Đổi cách làm (không tương thích với quy trình 1.x):

- **Hướng art thị trường US** (playable ad và TikTok Mini Games): reference mới `references/us-art-direction.md` gồm nhóm người chơi mục tiêu (mặc định nam 18-34 mid-core), 6 bảng màu, quy tắc tương phản, theme bank Mỹ, đa dạng màu da NPC và checklist an toàn quảng cáo US. Báo cáo có thêm mục an toàn quảng cáo.
- **Chỉ đổi màu theo mặc định**: nhân vật đổi màu và độ bóng từng material; môi trường đổi màu và phủ texture pixel. Gỡ phần, phụ kiện, scale xương, đồ trang trí chỉ khi người dùng yêu cầu. Trời, sương, ánh sáng là tùy chọn.
- **Thứ tự bước mới**: chọn theme và skin trước, rồi concept. Concept là ảnh thật được tô màu lại (không vẽ tự do): key art và sheet môi trường chỉnh trên ảnh sạch của game, colourway nhân vật chỉnh trên ảnh render skin, tô theo nhóm material.
- Step 0 xác định skin nào đóng vai nào bằng cách render từng skin trong game và so với ảnh chụp.

Script:

- `qa.mjs`: `--clean` chụp riêng cảnh 3D không HUD ở tỉ lệ 2:3 và 3:2 (làm ảnh gốc concept); `--probe "#hex,..."` tô từng màu thành magenta để biết màu đó là bề mặt nào và đổi màu có lên hình không; với `--original` thêm cảnh báo "visible change" (dưới 15% khung 3D đổi) kèm `visible-change.png`; draw call và tam giác đo ở góc nhìn cố định trước khi chơi (trước đây đo lúc di chuyển ngẫu nhiên nên nhiễu); không chèn runtime vào file đã nhúng sẵn.
- `render-glb.mjs`: `--clean` (không chữ) và `--aspect 3:2` cho ảnh gốc concept.
- `gen-image.mjs`: ảnh `--ref` đầu tiên là ảnh được chỉnh; mặc định dọc `1024x1536`; sửa lỗi đường dẫn có dấu cách trên Windows; thử `gpt-image-1.5` rồi `gpt-image-1` (hoặc `OPENAI_IMAGE_MODEL`); chỉ lấy ảnh Codex tạo trong lần chạy này.
- `glb-edit.mjs`: gỡ mesh rỗng sau khi bỏ hết primitive.
- `reskin-runtime.js`: bắt renderer và camera từ lệnh vẽ (three.js r128 không báo renderer qua devtools); `ReskinKit.snapshot()` và `ReskinKit.main()`; chuyển màu sRGB theo renderer của scene chính; texture vẽ bằng code gắn hệ màu sRGB. Hook cũ trên Skyforge có thể trông hơi tối hơn khi build lại, vì trước đây bước chuyển màu không chạy.

### 1.0.0

Bản đầu tiên.
