/** Pure geometry, displacement, and low-Z guardrail helpers for Fold Mix bed calibration. */
(function () {
  function roundN(v, d) {
    const f = 10 ** d;
    return Math.round(v * f) / f;
  }

  function clamp(v, lo, hi) {
    return Math.min(hi, Math.max(lo, v));
  }

  function lowZBlockedReason(currZ, deltaZ) {
    if (currZ === null || currZ === undefined || deltaZ >= 0) return "";
    if (currZ <= 3.0 && deltaZ <= -5.0) {
      return "防撞锁定：当前 Z ≤ 3 mm，禁止单次下降 ≥ 5 mm，请用 ≤ 1 mm 微调。";
    }
    if (currZ <= 12.0 && deltaZ <= -10.0) {
      return "安全锁定：当前 Z ≤ 12 mm，禁止单次下降 ≥ 10 mm，请用 ≤ 5 mm。";
    }
    return "";
  }

  function computeDeltaFromHome(pos, axisMin, axisMax, homeOrigin) {
    if (!Array.isArray(pos) || pos[0] === null || pos[1] === null || pos[2] === null) {
      return null;
    }
    const maxY = Array.isArray(axisMax) && typeof axisMax[1] === "number" ? axisMax[1] : 150;
    const maxZ = Array.isArray(axisMax) && typeof axisMax[2] === "number" ? axisMax[2] : 128;
    const minX = Array.isArray(axisMin) && typeof axisMin[0] === "number" ? axisMin[0] : 0;
    const origin = Array.isArray(homeOrigin) && homeOrigin.length >= 3
      ? homeOrigin
      : [minX, maxY, maxZ];
    return {
      dx: roundN(pos[0] - origin[0], 2),
      dy: roundN(pos[1] - origin[1], 2),
      dz: roundN(pos[2] - origin[2], 2),
    };
  }

  function computeSummary(points, zPaper, currentEndstop) {
    const p = points || {};
    const corners = [p.back_left, p.back_right, p.front_left, p.front_right];
    const recordedCount = corners.filter(Boolean).length;
    if (recordedCount < 4) return { ready: false, recordedCount };

    const { back_left: bl, back_right: br, front_left: fl, front_right: fr } = p;
    const insXMin = roundN(Math.max(bl.x, fl.x), 2);
    const insXMax = roundN(Math.min(br.x, fr.x), 2);
    const insYMin = roundN(Math.max(fl.y, fr.y), 2);
    const insYMax = roundN(Math.min(bl.y, br.y), 2);
    const width = roundN(insXMax - insXMin, 2);
    const depth = roundN(insYMax - insYMin, 2);
    const zs = corners.map((c) => c.z);
    const zMin = roundN(Math.min(...zs), 3);
    const zMax = roundN(Math.max(...zs), 3);
    const zMean = roundN(zs.reduce((a, b) => a + b, 0) / 4, 3);
    const zRef = p.center ? p.center.z : zMean;
    const hasEndstop = currentEndstop !== null && currentEndstop !== undefined;
    const suggestedEndstop = zPaper && hasEndstop && Math.abs(zRef) <= 5.0
      ? roundN(currentEndstop - zRef, 3)
      : null;

    return {
      ready: true,
      recordedCount,
      inscribed_safe_window: {
        x_min: insXMin,
        x_max: insXMax,
        y_min: insYMin,
        y_max: insYMax,
        width,
        depth,
        center_x: roundN((insXMin + insXMax) / 2, 2),
        center_y: roundN((insYMin + insYMax) / 2, 2),
      },
      bounding_box: {
        x_min: roundN(Math.min(bl.x, fl.x), 2),
        x_max: roundN(Math.max(br.x, fr.x), 2),
        y_min: roundN(Math.min(fl.y, fr.y), 2),
        y_max: roundN(Math.max(bl.y, br.y), 2),
      },
      squareness_skew: {
        left_x_diff: roundN(bl.x - fl.x, 2),
        right_x_diff: roundN(br.x - fr.x, 2),
        back_y_diff: roundN(br.y - bl.y, 2),
        front_y_diff: roundN(fr.y - fl.y, 2),
      },
      z_stats: {
        min: zMin,
        max: zMax,
        mean: zMean,
        spread: roundN(zMax - zMin, 3),
        per_corner_delta_vs_mean: {
          back_left: roundN(bl.z - zMean, 3),
          back_right: roundN(br.z - zMean, 3),
          front_left: roundN(fl.z - zMean, 3),
          front_right: roundN(fr.z - zMean, 3),
        },
      },
      hasHighZ: (p.center ? [...corners, p.center] : corners).some((pt) => pt.z > 3.0),
      zRef,
      suggested_position_endstop: suggestedEndstop,
    };
  }

  const api = { roundN, clamp, lowZBlockedReason, computeDeltaFromHome, computeSummary };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.FoldMixCalMath = api;
})();
