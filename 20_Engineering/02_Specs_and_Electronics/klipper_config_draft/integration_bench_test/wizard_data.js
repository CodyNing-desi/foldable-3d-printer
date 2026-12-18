const STORAGE_KEY = "foldmix_wizard_v7";

function mkChoices(okLbl, revLbl, stuckLbl = "只嗡嗡震、走不动") {
  return [
    { val: "ok", label: okLbl, tone: "ok" },
    { val: "reversed", label: revLbl, tone: "rev" },
    { val: "no_move", label: "完全没动、也没声音", tone: "err" },
    { val: "buzz_only", label: stuckLbl, tone: "err" },
    { val: "wrong_axis", label: "动的是别的部位", tone: "err" },
  ];
}

const STEPS = [
  { id: "stepper_x", tab: "1. 喷头左右", title: "第 1 步：测试喷头左右移动", slot: "Motor1", dirPin: "!PE5",
    guide: "先把喷头用手推到横梁中间（06S_V2.3 已换夹上层带，务必先点动验证方向再回零）。先点「震一下」听声音/摸电机是否震动，再点「往右走 5 毫米」，看喷头实际往哪边走。",
    actions: [{ label: "① 先震一下", kind: "buzz" }, { label: "② 往右走 5 毫米", kind: "jog", dist: 5, vel: 5, primary: true }],
    choices: mkChoices("往右动了（正常）", "往左动了（方向反了）") },
  { id: "stepper_y", tab: "2. 热床前后", title: "第 2 步：测试热床前后移动", slot: "Motor2 (34mm)", dirPin: "PE1",
    guide: "先把热床用手推到导轨中间。先点「震一下」，再点「往前走 5 毫米」，看热床是不是朝你面前移动。",
    actions: [{ label: "① 先震一下", kind: "buzz" }, { label: "② 往前走 5 毫米（朝向你）", kind: "jog", dist: 5, vel: 5, primary: true }],
    choices: mkChoices("往前动了（正常）", "往后动了（方向反了）") },
  { id: "dual_z", tab: "3. 立柱上下（同步）", title: "第 3 步：测试左右立柱同步上下", slot: "Motor3A + Motor4", dirPin: "PB7 / PB3",
    guide: "左右丝杆共抬同一根横梁，必须同步上下。先看横梁离顶和底都有空隙；可先分别轻震左右电机确认响应，请以点「③ 左右同步往上走 2 毫米」后的现象勾选下方选项。",
    actions: [
      { label: "① 左电机原地轻震", kind: "buzz_axis", axis: "stepper_z" },
      { label: "② 右电机原地轻震", kind: "buzz_axis", axis: "stepper_z1" },
      { label: "③ 左右同步往上走 2 毫米", kind: "gcode", gcode: "SET_KINEMATIC_POSITION Z=80\nG91\nG1 Z2 F120\nG90\nM400\nM84", primary: true },
      { label: "④ 左右同步往下退 2 毫米", kind: "gcode", gcode: "SET_KINEMATIC_POSITION Z=80\nG91\nG1 Z-2 F120\nG90\nM400\nM84" },
    ],
    choices: [
      { val: "both_up", label: "左右一起平稳往上（正常）", tone: "ok" },
      { val: "both_down", label: "左右一起平稳往下（两边都反了）", tone: "rev" },
      { val: "left_up_right_down", label: "左往上、右往下（右边反了）", tone: "rev" },
      { val: "left_down_right_up", label: "左往下、右往上（左边反了）", tone: "rev" },
      { val: "left_only", label: "只有左边动、右边没动", tone: "err" },
      { val: "right_only", label: "只有右边动、左边没动", tone: "err" },
      { val: "none_or_buzz", label: "两边都没动 / 只嗡嗡响", tone: "err" },
    ] },
  { id: "extruder", tab: "4. 挤出齿轮", title: "第 4 步：测试喷头挤出齿轮", slot: "Motor5 (Sprite Pro)", dirPin: "PG12",
    guide: "盯着喷头上方压料扳手旁边的黑色大齿轮。点下面按钮，看齿轮有没有正常转动（不用装耗材，冷态直接转）。",
    actions: [{ label: "① 先震一下", kind: "buzz" }, { label: "② 让齿轮向前转一下", kind: "jog", dist: 10, vel: 3, primary: true }],
    choices: mkChoices("齿轮正常转了", "反方向转了", "只嗡嗡震、转不动") },
];

const HOME_ITEMS = [
  { id: "home_z", label: "1. 试上下回顶", cmd: "G28 Z" },
  { id: "home_x", label: "2. 试喷头回左", cmd: "G28 X" },
  { id: "home_y", label: "3. 试热床回前", cmd: "G28 Y" },
  { id: "home_all", label: "4. 全部一起回零", cmd: "G28" },
];

function createDefaultState() {
  const axes = {};
  STEPS.forEach((s) => {
    axes[s.id] = { buzzed: false, status: "untested", movedAxis: "", note: "" };
  });
  const homing = {};
  HOME_ITEMS.forEach((h) => { homing[h.id] = { result: "未测", note: "" }; });
  return { stepIdx: 0, axes, homing, endstops: {}, klipperState: "unknown", savedInfo: "" };
}

function loadState() {
  const base = createDefaultState();
  try {
    const raw = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
    if (!raw) return base;
    return {
      ...base,
      ...raw,
      axes: { ...base.axes, ...(raw.axes || {}) },
      homing: { ...base.homing, ...(raw.homing || {}) },
    };
  } catch {
    return base;
  }
}

function invertPin(pin) {
  return pin.startsWith("!") ? pin.slice(1) : `!${pin}`;
}

function choiceLabel(step, val) {
  const found = step.choices.find((c) => c.val === val);
  return found ? found.label : "还没选";
}

function expandAxesForReport() {
  const zRec = state.axes.dual_z;
  const zStep = STEPS.find((s) => s.id === "dual_z");
  const zChoice = choiceLabel(zStep, zRec.status);
  const zMap = {
    both_up: ["ok", "ok"],
    both_down: ["reversed", "reversed"],
    left_up_right_down: ["ok", "reversed"],
    left_down_right_up: ["reversed", "ok"],
    left_only: ["moved_unverified", "no_move"],
    right_only: ["no_move", "moved_unverified"],
    none_or_buzz: ["none_or_buzz", "none_or_buzz"],
  };
  const [zStatus, z1Status] = zMap[zRec.status] || ["untested", "untested"];
  const rows = [];
  STEPS.forEach((s) => {
    const r = state.axes[s.id];
    if (s.id === "dual_z") {
      rows.push({ axis: "stepper_z", label: "3. 左立柱（同步）", slot: "Motor3A (左Z)", current_dir_pin: "PB7", buzzed: Boolean(r.buzzedLeft), status: zStatus, movedAxis: "", note: r.note, human_choice: zChoice });
      rows.push({ axis: "stepper_z1", label: "3. 右立柱（同步）", slot: "Motor4 (右Z)", current_dir_pin: "PB3", buzzed: Boolean(r.buzzedRight), status: z1Status, movedAxis: "", note: r.note, human_choice: zChoice });
    } else {
      rows.push({ axis: s.id, label: s.tab, slot: s.slot, current_dir_pin: s.dirPin, buzzed: r.buzzed, status: r.status, movedAxis: r.movedAxis, note: r.note, human_choice: choiceLabel(s, r.status) });
    }
  });
  return rows;
}

function buildPayload() {
  const dirPatches = [];
  const faults = [];
  const rows = expandAxesForReport();
  rows.forEach((row) => {
    if (row.status === "reversed") dirPatches.push({ axis: row.axis, old_dir_pin: row.current_dir_pin, new_dir_pin: invertPin(row.current_dir_pin) });
    else if (row.status !== "ok") faults.push({ axis: row.axis, label: row.label, status: row.status, movedAxis: row.movedAxis, note: row.note });
  });
  return {
    schema: "foldmix_r4_integration_direction_report_v1",
    generated_at: new Date().toISOString(),
    klipper_state: state.klipperState,
    endstops: state.endstops,
    axes: rows.map(({ label, ...rest }) => rest),
    homing: HOME_ITEMS.map((h) => ({ id: h.id, cmd: h.cmd, ...state.homing[h.id] })),
    derived_summary: {
      dir_pin_changes: dirPatches,
      unresolved_or_faults: faults,
      ready_for_full_g28: dirPatches.length === 0 && faults.length === 0,
    },
  };
}
