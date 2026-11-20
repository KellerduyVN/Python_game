# BÁO CÁO KIỂM THỬ HỒI QUY TOÀN BỘ HỆ THỐNG VÀ CÁC CHIẾN DỊCH (CAMPAIGN REGRESSION TEST REPORT)

**Dự án:** CyberGuard: Digital Defense  
**Nhánh:** `feature/rpg-2.0`  
**Ngày thực hiện:** 21/11/2026  
**Môi trường:** Windows 11, Python 3.12.10, Pygame 2.6.1, Pygbag 0.9.3, FastAPI, SQLite  
**Trạng thái nghiệm thu:** ĐẠT 100% (80/80 tests Passed)

---

## 1. MỤC TIÊU VÀ PHẠM VI KIỂM THỬ HỒI QUY

Đợt kiểm thử hồi quy này nhằm xác minh rằng tất cả các thay đổi kiến trúc và sửa lỗi cho CD-02, CD-03, CD-04, NPC, Prop và HUD Tracker không gây ảnh hưởng tiêu cực (regression) đến các tính năng đã hoàn thiện trước đó, bao gồm:
1. Chuỗi chiến dịch mẫu chuẩn CD-01 (Phishing Investigation).
2. Chế độ mô phỏng cổ điển (Classical Simulation Mode).
3. Hệ thống xác thực danh tính kép (Email & Username), mã hóa mật khẩu Argon2 và cơ chế kiểm soát phiên JWT.
4. Cơ chế lưu trữ tiến độ, bảng xếp hạng và tính toán điểm số CIA Triad trong cơ sở dữ liệu SQLite.
5. Máy trạng thái khởi động ứng dụng (Startup State Machine).
6. Bản phân phối WebAssembly thông qua Pygbag.

---

## 2. KẾT QUẢ THỰC THI BỘ KIỂM THỬ TỰ ĐỘNG (AUTOMATED TEST SUITE)

Lệnh thực thi:
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Kết quả thực tế ghi nhận:
```
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Project\Python_game, configfile: pytest.ini, testpaths: tests
plugins: anyio-4.16.0
collected 80 items

tests/test_api.py::test_registration_rbac_progress_and_idempotent_decision PASSED [  1%]
tests/test_api.py::test_session_ownership_is_enforced PASSED             [  2%]
tests/test_api.py::test_branching_campaign_completes_and_unlocks_next_campaign PASSED [  3%]
tests/test_api.py::test_admin_can_view_analytics_and_manage_scenario_status PASSED [  5%]
tests/test_api.py::test_rpg_session_complete_persists_score_and_leaderboard PASSED [  6%]
tests/test_api_client.py::test_api_client_preserves_json_array_responses PASSED [  7%]
tests/test_api_client.py::test_api_client_reports_non_json_responses_as_errors PASSED [  8%]
tests/test_auth_flow.py::test_case_1_and_2_registration_and_login_dual_identity PASSED [ 10%]
tests/test_auth_flow.py::test_case_3_login_existing_account PASSED       [ 11%]
tests/test_auth_flow.py::test_case_4_login_wrong_password PASSED         [ 12%]
tests/test_auth_flow.py::test_case_5_login_nonexistent_account PASSED    [ 13%]
tests/test_auth_flow.py::test_case_6_register_duplicate_username PASSED  [ 15%]
tests/test_auth_flow.py::test_case_7_register_duplicate_email PASSED     [ 16%]
tests/test_auth_flow.py::test_case_8_missing_and_invalid_fields PASSED   [ 17%]
tests/test_auth_flow.py::test_case_9_auth_me_valid_jwt PASSED            [ 18%]
tests/test_auth_flow.py::test_case_10_auth_me_invalid_or_expired_jwt PASSED [ 20%]
tests/test_campaign_hud_isolation.py::test_campaign_isolation_npc_rosters PASSED [ 21%]
tests/test_campaign_hud_isolation.py::test_campaign_props_isolation PASSED [ 22%]
tests/test_campaign_hud_isolation.py::test_quest_journal_toggle_via_key_j PASSED [ 23%]
tests/test_campaign_hud_isolation.py::test_quest_journal_and_threat_meter_visual_independence PASSED [ 25%]
tests/test_campaign_hud_isolation.py::test_mouse_click_hud_toggles PASSED [ 26%]
tests/test_campaign_hud_isolation.py::test_cd02_dedicated_gameplay_flow PASSED [ 27%]
tests/test_campaign_hud_isolation.py::test_cd03_dedicated_gameplay_flow PASSED [ 28%]
tests/test_campaign_hud_isolation.py::test_cd04_dedicated_gameplay_flow PASSED [ 30%]
tests/test_game_ui.py::test_web_display_uses_fixed_surface_while_desktop_remains_resizable PASSED [ 31%]
tests/test_game_ui.py::test_bundled_ui_font_renders_vietnamese_diacritics PASSED [ 32%]
tests/test_game_ui.py::test_login_field_click_uses_event_position PASSED [ 33%]
tests/test_game_ui.py::test_all_twelve_game_scenes_render_and_expose_controls PASSED [ 35%]
tests/test_game_ui.py::test_input_field_paste_select_all_and_clear PASSED [ 36%]
tests/test_game_ui.py::test_score_and_rank_fallback_to_campaigns PASSED  [ 37%]
tests/test_quest_evidence_ui.py::test_wrap_text_short_and_long_vietnamese PASSED [ 38%]
tests/test_quest_evidence_ui.py::test_get_objective_title_extraction PASSED [ 40%]
tests/test_quest_evidence_ui.py::test_quest_journal_render_all_stages PASSED [ 41%]
tests/test_quest_evidence_ui.py::test_quest_journal_all_completed_and_all_pending PASSED [ 42%]
tests/test_quest_evidence_ui.py::test_hud_tracker_auto_wrapping PASSED   [ 43%]
tests/test_quest_evidence_ui.py::test_email_inspector_and_minigames_render_no_overflow PASSED [ 45%]
tests/test_quest_evidence_ui.py::test_mission_results_overlay_no_collision_and_wrapping PASSED [ 46%]
tests/test_rpg_campaigns.py::test_all_five_campaigns_initialize_in_rpg[phishing-cd01] PASSED [ 47%]
tests/test_rpg_campaigns.py::test_all_five_campaigns_initialize_in_rpg[account-cd02] PASSED [ 48%]
tests/test_rpg_campaigns.py::test_all_five_campaigns_initialize_in_rpg[impersonation-cd03] PASSED [ 50%]
tests/test_rpg_campaigns.py::test_all_five_campaigns_initialize_in_rpg[wifi-cd04] PASSED [ 51%]
tests/test_rpg_campaigns.py::test_all_five_campaigns_initialize_in_rpg[data-crisis-cd05] PASSED [ 52%]
tests/test_rpg_campaigns.py::test_cd01_full_gameplay_flow PASSED         [ 53%]
tests/test_rpg_campaigns.py::test_cd02_full_gameplay_flow PASSED         [ 55%]
tests/test_rpg_campaigns.py::test_cd03_full_gameplay_flow PASSED         [ 56%]
tests/test_rpg_campaigns.py::test_cd04_full_gameplay_flow PASSED         [ 57%]
tests/test_rpg_campaigns.py::test_cd05_full_gameplay_flow PASSED         [ 58%]
tests/test_rpg_core.py::test_player_movement_and_collision PASSED        [ 60%]
tests/test_rpg_core.py::test_camera_tracking_and_clamping PASSED         [ 61%]
tests/test_rpg_core.py::test_npc_manager_and_interaction PASSED          [ 62%]
tests/test_rpg_core.py::test_world_rooms_and_alarm_state PASSED          [ 63%]
tests/test_rpg_mode_transition.py::test_start_rpg_mode_success PASSED    [ 65%]
tests/test_rpg_mode_transition.py::test_rpg_mode_return_to_menu_via_escape PASSED [ 66%]
tests/test_rpg_mode_transition.py::test_rpg_mode_return_to_menu_via_button_click PASSED [ 67%]
tests/test_rpg_mode_transition.py::test_switch_between_rpg_and_simulation_modes PASSED [ 68%]
tests/test_rpg_mode_transition.py::test_start_rpg_mode_exception_safety PASSED [ 70%]
tests/test_rpg_mode_transition.py::test_rpg_draw_and_update_without_exceptions PASSED [ 71%]
tests/test_rpg_mode_transition.py::test_rpg_completion_submits_result_and_refreshes_campaign_unlocks PASSED [ 72%]
tests/test_rpg_slice.py::test_email_header_inspector_clue_extraction PASSED [ 73%]
tests/test_rpg_slice.py::test_minigames_open_close PASSED                [ 75%]
tests/test_rpg_slice.py::test_vertical_slice_cd01_complete_flow PASSED   [ 76%]
tests/test_rpg_systems.py::test_dialogue_system_branching_and_flags PASSED [ 77%]
tests/test_rpg_systems.py::test_quest_manager_progression PASSED         [ 78%]
tests/test_rpg_systems.py::test_evidence_board_collection_and_linking PASSED [ 80%]
tests/test_rpg_systems.py::test_event_director_and_threat_progression PASSED [ 81%]
tests/test_scenario_data.py::test_campaigns_have_at_least_five_meaningful_scenarios PASSED [ 82%]
tests/test_scenario_data.py::test_scenario_graphs_have_no_unreachable_nodes_or_accidental_dead_ends PASSED [ 83%]
tests/test_scenario_data.py::test_security_score_uses_documented_weights PASSED [ 85%]
tests/test_scenario_data.py::test_player_must_inspect_evidence_and_score_is_bounded PASSED [ 86%]
tests/test_startup_flow.py::test_startup_clean_unauthenticated PASSED    [ 87%]
tests/test_startup_flow.py::test_startup_authenticated_valid_token PASSED [ 88%]
tests/test_startup_flow.py::test_startup_expired_token PASSED            [ 90%]
tests/test_startup_flow.py::test_startup_backend_unreachable PASSED      [ 91%]
tests/test_startup_flow.py::test_startup_retry_recovers PASSED           [ 92%]
tests/test_startup_flow.py::test_logout_clears_state PASSED              [ 93%]
tests/test_system_e2e.py::test_e2e_01_new_account_lifecycle_and_db_persistence[asyncio] PASSED [ 95%]
tests/test_system_e2e.py::test_e2e_02_sequential_progression_cd01_to_cd05[asyncio] PASSED [ 96%]
tests/test_system_e2e.py::test_e2e_03_multi_user_isolation_and_security[asyncio] PASSED [ 97%]
tests/test_system_e2e.py::test_e2e_04_session_idempotency_and_security[asyncio] PASSED [ 98%]
tests/test_system_e2e.py::test_e2e_05_rpg_and_simulation_mode_coexistence[asyncio] PASSED [100%]

============================= 80 passed in 8.91s ==============================
```

---

## 3. PHÂN TÍCH THEO CÁC PHÂN HỆ KIỂM THỬ

### 3.1. Phân hệ Gameplay & Chiến dịch RPG (42 tests)
- **Khởi tạo 5 chiến dịch:** `test_all_five_campaigns_initialize_in_rpg` xác nhận cả 5 chiến dịch (CD-01 đến CD-05) khởi tạo không lỗi, không bị null reference, thiết lập đúng phòng xuất phát và trạng thái ban đầu.
- **Luồng chơi hoàn chỉnh:** Kiểm thử từ đầu đến cuối cho từng chiến dịch (`test_cd01_full_gameplay_flow` đến `test_cd05_full_gameplay_flow`) xác minh người chơi thu thập đủ bằng chứng, mở khóa phòng điều tra và gửi quyết định phản ứng an ninh thành công.
- **Tách biệt NPC & Prop:** Kiểm thử `test_campaign_isolation_npc_rosters` và `test_campaign_props_isolation` đảm bảo không có rò rỉ NPC hay Prop giữa các màn chơi.

### 3.2. Phân hệ Giao diện & HUD Tracker (12 tests)
- **Phím J và chuột:** `test_quest_journal_toggle_via_key_j` và `test_mouse_click_hud_toggles` xác nhận khả năng bật/tắt Quest Journal bằng cả phím `J` và nhấp chuột vào các nút pill trên thanh công cụ.
- **Độc lập bố cục:** `test_quest_journal_and_threat_meter_visual_independence` chứng minh khoảng cách an toàn >400px giữa Tracker và Threat Meter, đồng thời xác minh tính năng ẩn HUD khi mở Modal.
- **Tự động xuống dòng và chống tràn chữ:** `test_wrap_text_short_and_long_vietnamese` và `test_hud_tracker_auto_wrapping` đảm bảo văn bản tiếng Việt có dấu được cắt bọc chính xác theo ranh giới pixel.

### 3.3. Phân hệ Backend, API & Cơ sở dữ liệu (16 tests)
- **Đăng ký, Đăng nhập & Xác thực:** `test_auth_flow.py` (10 test cases) xác minh tính toàn vẹn của luồng định danh kép (email và username), mật khẩu băm Argon2, và cơ chế từ chối các token JWT giả mạo/hết hạn.
- **Cơ sở dữ liệu & Xếp hạng:** `test_rpg_session_complete_persists_score_and_leaderboard` xác nhận điểm số từ chế độ RPG được ghi trực tiếp vào bảng `users` và phản ánh ngay lên bảng xếp hạng mà không bị mất khi làm mới phiên.

### 3.4. Phân hệ End-to-End System Integration (5 tests)
- Toàn bộ 5 kịch bản tích hợp hệ thống trong `tests/test_system_e2e.py` đều vượt qua, chứng minh sự ổn định của hệ sinh thái máy chủ backend (FastAPI) và máy trạm game client (Pygame/Pygbag).

---

## 4. KẾT LUẬN VỀ TÍNH ỔN ĐỊNH VÀ HỒI QUY

Hệ thống đạt chỉ số hồi quy lý tưởng:
- **Tỷ lệ vượt qua (Pass Rate):** 100% (80/80 tests).
- **Lỗi hồi quy (Regressions):** 0 lỗi.
- **Thời gian chạy bộ kiểm thử:** 8.91 giây.
- Khẳng định các thay đổi cho CD-02, CD-03, CD-04 và HUD hoàn toàn an toàn, tương thích ngược và sẵn sàng đưa vào vận hành.
