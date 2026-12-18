# Fold Mix R4.0 + Electrics Box v3 Klipper Configuration Drafts (`klipper_config_draft`)

> Updated: 2026-12-18
> **Group 8 wax extrusion, 2026-12-18** — [Bench procedure](wax_heater_bench_test/2026-12-18_蜡头挤出单测_v1.0.md) · [Standalone printer.cfg](wax_heater_bench_test/printer_bench_wax_extrusion.cfg). Selected pad target 60 °C and plunger speed 0.4 mm/s. Input cap and pad cutoff 65 °C, MCU limit 70 °C. Confirm physical zero before use. Reusable defaults tested offline only.
>
> Earlier integration status: **OFFLINE DRAFT** (`stageB` 4-axis bench test passed on `2026-12-11`; Sprite Pro bench passed on `2026-12-14`; CB1 rolled back to `printer_safe_kinematics_none.cfg`; `bed_endstops_bench_test/` added offline `2026-12-15`)

This directory holds the modular Klipper configuration skeleton, pin-verified Manta M8P V2.0 R4.0 draft, toolhead profiles, macros, and `foldmix-head-detect` CAN UUID auto-switching service prototype.

## File Structure

- `printer_r4_draft.cfg` — **Primary R4.0 host skeleton** for **Manta M8P V2.0 + CB1 V2.2** (`cartesian`, no Z probe, `Y_max` right-front endstop, dual-Z independent upper-column endstops `PF2`/`PF1` with `Tr8×8` `rotation_distance: 8`, `[skew_correction]`, `[heater_bed]`, global `[idle_timeout] timeout: 600` protecting dual-head PLA/bed defaults, and temperature sensors; external 220V NC E-stop replaces K1/interlock).
- `printer_bench_draft.cfg` — Legacy R2.9 host skeleton kept for reference (`[z_tilt]` / `K1` interlock template; superseded by `printer_r4_draft.cfg`).
- `toolheads/toolhead_none.cfg` — Safe unloaded / no-toolhead profile (also deployed in read-only form on CB1).
- `toolheads/toolhead_pla_draft.cfg` — PLA verification head (`EBB36 CAN V1.2`, single hotend, `ADXL345`, `Y_offset = -12 mm`).
- `toolheads/toolhead_sprite_pro_m8p_draft.cfg` — **Offline draft only**: Creality Sprite Pro full upgrade kit directly on Manta M8P V2.0 (`Motor5 PG13/PG12/!PG15/PG14`, `HE0=PA0`, `TH0=PB0`, hotend fan `FAN2=PF6`, part fan `FAN3=PF8` with `VF2/VF3` jumpered horizontally to `VIN 24V`; `rotation_distance: 7.531` without `gear_ratio` to avoid 3.5x over-extrusion; `[tmc2209 extruder]` commented by default for Standalone `D7` compatibility, or `run_current: 0.600` when a UART-capable fifth driver is fitted). Never activate for a 24P-only OEM head or before full-kit and pinout verification; arrange an owned fifth driver before returning `D7`.
- `toolheads/toolhead_wax_draft.cfg` — Wax piston extruder head (`EBB36 CAN V1.2`, `24V 10W` `50×50 mm` silicone heater pad on `HE0` after `30W` cartridge retirement + Bambu A1 `Generic 3950` on pad surface `TH0`; `2026-12-16` bench baseline `watermark ±1 °C`, `max_power: 0.75`, `max_temp: 60 °C` pending thermal-limit signoff, `[verify_heater extruder]` `check_gain_time: 70 / max_error: 120 / hysteresis: 5 / heating_gain: 1`, `[gcode_macro M140/M190]` wax-mode bed lock, `2 mm` T8 leadscrew, onboard `TMC2209`, plunger NC home switch on `^EBBCan:PB6`, `4010` fan on `FAN2` `EBBCan:PA1`, `PA = 0`, legacy `Y_offset = -39 mm` pending R4.0 `H-14` measurement).
- `2026-12-10_蜡头GH与Python_Gcode接口合同_R4.0.md` — One-page cross-group (`Group 11 × Group 8 × Algorithm`) relative-extrusion (`M83`) G-code & macro contract (unit mapping, `WAX_PRINT_START` / `WAX_PRINT_END` / `WAX_SAFE_ABORT` lifecycle, `24V 10W` silicone-pad `max_temp: 60 °C` / `verify_heater` / `idle_timeout: 600` / `PB6` safety boundaries).
- `macros_fold_calib_draft.cfg` — R4.0 `FOLD_UNFOLD_CALIBRATE` (`G28` dual-Z upper-endstop homing → `SKEW_PROFILE LOAD=hinge_yz_baseline`; `Z_TILT_ADJUST` retired).
- `macros_wax_extrusion_draft.cfg` — Wax piston preload, travel depressurize/recover, stop-relief, parameterized `PLUNGE_MM`, and dual-head safe thermal lifecycle macros (`WAX_PRIME_PRELOAD`, `WAX_TRAVEL_DEPRESSURIZE`, `WAX_TRAVEL_RECOVER`, `WAX_STOP_RELIEF`, `PLUNGE_MM`, `WAX_PRINT_START`, `WAX_PRINT_END`, `WAX_SAFE_ABORT`).
- `macros_temp_fan_linkage_draft.cfg` — Automated temperature-to-fan linkage (`> 56.0 °C` ON / `<= 54.0 °C` OFF with `2.0 °C` hysteresis watchdog + `[temperature_fan]` native option).
- `foldmix-head-detect.sh` & `foldmix-head-detect.service` — Pre-Klipper systemd oneshot script that queries `can0` UUIDs and updates the `toolhead_active.cfg` symlink automatically (falling back to `toolhead_none.cfg`).
- `motor_bench_test/` — Unloaded desktop motor, enclosure fan & TMC2209 bring-up pack (`2026-12-08` T0/T1 frame, no heaters / no `G28` homing):
  - `2026-12-05_今晚电机测试分工与接线指南.md` — Two-person collaboration workflow, power-off safety gates, and step-by-step wiring guide (with `m8p_v20_wiring_ref/` official diagrams).
  - `m8p_v20_wiring_ref/` — Official BTT Manta M8P V2.0 interface, pinout, VBB/UART/DIAG jumper reference diagrams (5 `.webp` files).
  - `printer_safe_kinematics_none.cfg` — Minimal safe `kinematics: none` baseline config (`deploySafe` target; includes `CB1_CPU`/`M8P_MCU` sensors and dual `4010` enclosure fans `PF7`/`PF9`).
  - `printer_bench_stageA_single_x.cfg` — Stage A single-motor check (`kinematics: none` + `[manual_stepper test_m1]` on Motor1 + dual `4010` enclosure fans `PF7`/`PF9`).
  - `printer_bench_stageB_4axis.cfg` — Stage B four-axis & endstop check (`Motor1~Motor4`, Standalone 16-microstep mode for purple `TMC2209-LA`, dual `4010` enclosure fans `PF7`/`PF9`, `G28` forbidden on desk).
  - `macros_motor_bench_test.cfg` — ASCII-only clamped test macros (`BENCH_A_*`, `BENCH_B_*`, `BENCH_ENDSTOPS`, `BENCH_OFF`, `BENCH_FANS_ON`, `BENCH_FANS_OFF`).
  - `deploy_motor_bench_cb1.ps1` — PowerShell 5.1 `deploySafe` / `backup` / `stageA` / `stageB` / `rollback` / `status` helper with auto WLAN `BindIp` (Mihomo TUN bypass) and zero-SSH `-UseHttp` Moonraker mode.
  - `tonight_motor_test_checklist.md` — Morning T0/T1 bench test recording framework (pre-filled 12-06/12-07 verified baselines, cold gates, fan check, 6×TMC2209 screening, endstops, R4.0 alignment).
- `sprite_pro_bench_test/` — Zero-SSH HTTP bench bring-up pack for the arrived `Creality Sprite Pro` full kit wired directly to `Manta M8P V2.0` (`kinematics: none`, zero XYZ motion):
  - `printer_bench_sprite_pro.cfg` — Standalone `16`-microstep `Motor5` (`PG13/PG12/!PG15` with borrowed `D7`), `HE0 (PA0)`, `TH0 (PB0)`, `FAN2 (PF6)` / `FAN3 (PF8)` (`VF2/VF3 = VIN 24V`), dual box fans (`PF7`/`PF9`), and clamped ASCII-only bench macros (`SPRITE_*`, `BENCH_FANS_*`).
  - `deploy_sprite_pro_bench_http.ps1` — PowerShell 5.1 zero-SSH Moonraker HTTP `status` / `deploySpriteBench` / `off` / `rollback` helper with auto WLAN `BindIp` (Mihomo TUN bypass).
  - `sprite_pro_bench_test_record.md` — Cold multimeter gate checklist (`HE0`, `TH0`, `Motor5`, `VF2/VF3`, `D7 Vref`), `M8P` pinout reference table, and 6-stage powered test log (`PENDING`).
  - `Fold_Mix_SpritePro_打印头延长线_乐高式小白说明书.html` — Audited standalone LEGO-style interactive wiring manual (`STEP 01–12`, `BOM`, `Manta M8P` board callouts; patched `STEP 05/07/09/10/12` polarity/shield/DIAG/deploySafe details).
- `bed_endstops_bench_test/` — Zero-SSH HTTP bench bring-up pack & standalone LEGO-style tutorial for pre-integration final component tests (`kinematics: none`, zero `[stepper_*]`, `G28` impossible):
  - `printer_bench_bed_endstops.cfg` — `kinematics: none` config with 4× `[gcode_button]` endstops (`^!PF4/PF3/PF2/PF1`), `[heater_bed]` (`PF5/PB1`, `max_power: 0.85` clamping `4.0 Ω` bed to `122.4 W <= 125 W`), dual box fans (`PF7`/`PF9`), and ASCII bench macros (`BED_ENDSTOPS_STATUS`, `BED_HEAT_40`, `BED_HEAT_SAFE`, `BED_PID_60`, `BED_OFF`).
  - `deploy_bed_endstops_http.ps1` — PowerShell 5.1 zero-SSH Moonraker HTTP `status` / `deployBedEndstops` / `off` / `rollback` helper with auto WLAN `BindIp` (Mihomo TUN bypass) and 6-item 24V safety gate.
  - `bed_endstops_bench_test_record.md` — Offline `PENDING` signoff sheet for `E5` insulation/cold resistance, 4-channel `SS-5GL2` polarity inference, and heated bed `40 °C` / `60 °C PID` checks.
  - `Fold_Mix_联测前最后组件测试_乐高式小白教程.html` — Pure offline LEGO-style interactive tutorial (`4` booklets / `10` steps, M8P pin callouts, one-click copy commands, `31`-field recorder, `7` live safety gates with `endstop_pin` & `max_power` auto-inference, and `.json`/`.md`/YAML export).
- `wax_heater_bench_test/` — Group 8 time-sliced zero-SSH HTTP wax bench pack (`kinematics: none`; heater-only and plunger profiles):
  - `printer_bench_wax_extrusion.cfg` — 2026-12-18 silicone pad and manual plunger profile. Use the bench procedure linked above.
  - `HANDOFF_第8组蜡头加热台架测试_Agent交接单.md` — Step-by-step operational handoff & 24V safety gates for Group 8's laptop/agent.
  - `deploy_wax_heater_http.ps1` — Zero-SSH Moonraker HTTP (`--noproxy '*'`) `status` / `deployWaxHeater` / `off` / `rollback` helper.
  - `printer_bench_wax_heater_only.cfg` — Self-contained `wax_heater` (`HE0=PB13` `24V 10W` silicone pad, `TH0=PA3` on pad, `watermark ±1 °C`, `max_power: 0.75`, `max_temp: 60`, `check_gain_time: 70`, `WAX_HEAT_SAFE` clamped `30–55 °C` with `WAX_HEAT_60`/`WAX_PID_60` blocked pending signoff), `wax_cooling_fan` (`FAN2=PA1`), `PB6` NC switch & `>56 °C` auxiliary watchdog config.
  - `printer_safe_3node_can_none.cfg` — Deterministic 3-node read-only `kinematics: none` rollback target (`5813e9584280` + `2ddc550f83f9`).
  - `wax_heater_test_record.md` — Cold resistance, `PID_CALIBRATE`, 2026-12-16 `10W` silicone-pad test log (including `verify_heater` vs `600 s` `idle_timeout` analysis), and rollback signoff sheet.

## Items Marked `# TBD_R4_BENCH` (Must Verify Before Full-Frame Motion)

1. **Leadscrew pitches (measure 1-revolution travel on site)**:
   - Dual-Z (`[stepper_z]` / `[stepper_z1]`): Group 11 BOM ordered `Tr8×8` (`300 mm`, `rotation_distance: 8`).
   - Wax plunger (`toolhead_wax_draft.cfg`): Group 8 BOM lacked lead spec; verify physical 1-rev travel (`rotation_distance: 2.0`).
2. **X / Y motor count, direction & pulley teeth**: verify actual motor count (`4` vs legacy BOM `3`), 20T GT2 pulleys (`rotation_distance: 40`), and `dir_pin` polarity during Phase 1 (`stageA`/`stageB`) and Phase 4.
3. **R4.0 homing directions, `position_endstop` & soft limits**:
   - `Y-12` sits at right-front (`homing_positive_dir: true` pending live direction check); `Z-12L/R` sit on middle-upper columns (`homing_positive_dir: true`, measure nozzle-to-bed height at `Z_max` to set `[stepper_z] position_endstop`).
   - Re-measure R4.0 `H-14` (`30 mL` syringe) wax nozzle XY offset and safe Y travel window (replacing legacy `-39 mm` / `-76.6 mm` R2.9 values in `toolhead_wax_draft.cfg`).
4. **Heated bed resistance / power & thermistor type**: measure cold resistance $R$ (`P = 576 / R`), clamp `[heater_bed] max_power` to `≤ 125 W` if $R < 4.61\ \Omega$, and verify `[heater_bed] sensor_type`.
5. **Phase 2 CAN status & firmware fallback**: M8P V2.0 was flashed with Klipper `v0.13.0-636` USB-to-CAN bridge (`1 Mbps`, UUID `5813e9584280`) on `2026-12-07` and `EBB36` (`2ddc550f83f9`, `v0.12.0-9-gbb4711c5d`) verified `ready` under pure 5V. Phase 1 motor screening now runs directly under CAN; keep the `v0.13.0-636` EBB36 build (`~/firmware_builds_20261207/`) as a protocol-mismatch fallback only.
6. **Wax plunger home switch & fan pins (pending Phase 3 bench verification)** — `^EBBCan:PB6` (NC micro-switch across `GND` + `PB6`) and `4010` fan on `FAN2` (`EBBCan:PA1`); verify physical switch polarity and `TEMP_FAN_WATCHDOG` linkage during bench bring-up.
