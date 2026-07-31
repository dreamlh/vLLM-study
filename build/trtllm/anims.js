  /* ============ 动画 · tactic 调优赛马 ============ */
  builders.tactic = function () {
    var root = document.getElementById("anim-tactic");
    var CANDS = [
      { id: "t0", name: "cuBLAS 通用", us: 118 },
      { id: "t1", name: "CUTLASS 128×128", us: 92 },
      { id: "t2", name: "CUTLASS 64×256", us: 71 },
      { id: "t3", name: "融合专用 kernel", us: 78 },
      { id: "t4", name: "cuBLASLt 启发式", us: 103 }
    ];
    var MAXUS = 125;
    var h = "";
    CANDS.forEach(function (c) {
      h += '<div class="tc-row" id="tcr-' + c.id + '">' +
        '<span class="tc-name">' + c.name + '</span>' +
        '<span class="tc-track"><i class="tc-bar" id="tcb-' + c.id + '"></i></span>' +
        '<span class="tc-us" id="tcu-' + c.id + '"></span></div>';
    });
    h += '<div class="demo-narr" id="tc-narr">点击「播放」开始</div>';
    root.innerHTML = h;
    var narr = document.getElementById("tc-narr");
    function el(id) { return document.getElementById(id); }
    function reset() {
      CANDS.forEach(function (c) {
        el("tcr-" + c.id).className = "tc-row";
        el("tcb-" + c.id).className = "tc-bar";
        el("tcb-" + c.id).style.width = "0";
        el("tcu-" + c.id).textContent = "";
      });
      narr.textContent = "…";
    }
    var steps = [
      function () {
        narr.textContent = "构建期 · 目标形状 GEMM [64 × 4096 × 4096]，5 个候选 kernel 入场 —— 用秒表说话";
      }
    ];
    CANDS.forEach(function (c, i) {
      steps.push(function () {
        el("tcb-" + c.id).style.width = (c.us / MAXUS * 100) + "%";
        el("tcu-" + c.id).textContent = c.us + " µs";
        narr.textContent = "实测候选 " + (i + 1) + "/5 ·「" + c.name + "」跑多次取稳定计时：" + c.us + " µs";
      });
    });
    steps.push(function () {
      CANDS.forEach(function (c) {
        if (c.us === 71) {
          el("tcb-" + c.id).classList.add("win");
          el("tcr-" + c.id).classList.add("winrow");
        } else {
          el("tcr-" + c.id).classList.add("lose");
        }
      });
      narr.textContent = "冠军诞生 ·「CUTLASS 64×256」以 71 µs 胜出 → 写入 engine，运行时零选择开销";
    });
    steps.push(function () {
      narr.textContent = "结局 · 启发式选择常有 10~30% 误差，实测没有 —— 但换一个形状档位冠军可能易主，所以每档各赛各的（这就是构建耗时的来源）";
    });
    makeStepper("tactic", { steps: steps, interval: 1500, reset: reset });
  };
