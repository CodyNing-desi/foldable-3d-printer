# Fold Mix v2.1 / R2 Klipper Bench Configuration Drafts (`klipper_config_draft`)

> Created: 2026-12-02  
> Status: **OFFLINE DRAFT — NOT ACTIVE ON CB1** (CB1 currently remains on safe read-only `kinematics: none` until 24V power & mechanical signoff)

This directory holds the modular Klipper configuration skeleton, pin-verified Manta M8P V2.0 bench draft, toolhead profiles, macros, and `foldmix-head-detect` CAN UUID auto-switching service prototype.

## File Structure

- `printer_bench_draft.cfg` — Host skeleton for **Manta M8P V2.0 + CB1 V2.2** (`X`, `Y`, independent dual `Z_L` / `Z_R`, `heater_bed`, `[z_tilt]`, `[skew_correction]`, `[gcode_button fold_interlock]`, and temperature sensors).
- `toolheads/toolhead_none.cfg` — Safe unloaded / no-toolhead profile (also deployed in read-only form on CB1).
- `toolheads/toolhead_pla_draft.cfg` — PLA verification head (`EBB36 CAN V1.2`, single hotend, `ADXL345`, `Y_offset = -12 mm`).
- `toolheads/toolhead_wax_draft.cfg` — Wax piston extruder head (`EBB36 CAN V1.2`, single-zone `24V 30W` heater on `HE0` + Bambu A1 `Generic 3950` on `TH0`, `65 °C` operating / `75 °C` hard cap, `2 mm` T8 leadscrew, onboard `TMC2209`, plunger NC home switch on `^EBBCan:PB6`, `4010` fan on `FAN2` `EBBCan:PA1`, `PA = 0`, `Y_offset = -39 mm`).
- `macros_fold_calib_draft.cfg` — `FOLD_UNFOLD_CALIBRATE` (`G28` → `Z_TILT_ADJUST` → `G28 Z` → `SKEW_PROFILE LOAD=hinge_yz_baseline`).
- `macros_wax_extrusion_draft.cfg` — Wax piston preload, travel depressurize/recover, stop-relief, and parameterized `PLUNGE_MM` plunge macro (`WAX_PRIME_PRELOAD`, `WAX_TRAVEL_DEPRESSURIZE`, `WAX_TRAVEL_RECOVER`, `WAX_STOP_RELIEF`, `PLUNGE_MM`).
- `macros_temp_fan_linkage_draft.cfg` — Automated temperature-to-fan linkage (`> 56.0 °C` ON / `<= 54.0 °C` OFF with `2.0 °C` hysteresis watchdog + `[temperature_fan]` native option).
- `foldmix-head-detect.sh` & `foldmix-head-detect.service` — Pre-Klipper systemd oneshot script that queries `can0` UUIDs and updates the `toolhead_active.cfg` symlink automatically (falling back to `toolhead_none.cfg`).

## Items Marked `# TBD_R2.9_SIGNOFF` (Must Verify Before 24V / Motion)

1. **Dual-Z leadscrew pitch** (`rotation_distance` in `[stepper_z]` / `[stepper_z1]`, currently placeholder `8`).
2. **X / Y motor direction & pulley teeth** (`dir_pin` polarity, `rotation_distance` assuming 20T GT2 = `40`).
3. **R2.9 soft limits & endstop coordinates**:
   - Y homing trigger at `-90.5 mm`, switch body collision at `-94.1 mm` (only `3.6 mm` overtravel margin) and wax-tray flange interference at `-76.6 mm`.
   - Z `position_max` vs `+177 mm` drag-chain bracket lip check.
   - X effective soft limit vs `160.3 mm` inner column clearance at Z motor height.
4. **Bed origin & `[z_tilt]` coordinates**: confirm whether `[0, 0]` is front-left corner of `180 × 180` bed or bed center (current draft assumes `[0..180, 0..180]`, Z screws at `X ±103 mm` from bed center → `-13, 90` and `193, 90`).
5. **Heated bed resistance / power & thermistor type** (`[heater_bed]` `sensor_type`).
6. **Hardware interlock pin polarity** (`^!PF0` vs `^PF0`) matched to final K1 relay auxiliary contact wiring.
7. **Toolhead CAN UUIDs** (`canbus_uuid` in `toolhead_pla_draft.cfg`, `toolhead_wax_draft.cfg`, and `foldmix-head-detect.sh`, CAN `1 Mbps`, Klipper `v0.13.0-636`), plus M8P V2.0 firmware upgrade to Klipper `v0.13.0` USB-to-CAN bridge mode.
8. **Wax plunger home switch & fan pins (locked, pending bench verification)** — `^EBBCan:PB6` (NC micro-switch across `GND` + `PB6`) and `4010` fan on `FAN2` (`EBBCan:PA1`); verify physical switch polarity and fan control policy during bench bring-up.
